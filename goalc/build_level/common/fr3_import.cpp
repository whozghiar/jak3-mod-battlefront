#include "fr3_import.h"

#include <algorithm>
#include <cmath>

#include "common/log/log.h"
#include "common/util/Assert.h"
#include "common/util/Serializer.h"
#include "common/util/compress.h"

#include "decompiler/level_extractor/extract_collide_frags.h"

#include "fmt/format.h"

namespace fr3_import {

tfrag3::Level load_fr3(const fs::path& path) {
  ASSERT_MSG(fs::exists(path), fmt::format("fr3 import: file not found: {}", path.string()));
  auto data = file_util::read_binary_file(path);
  auto decompressed = compression::decompress_zstd(data.data(), data.size());
  tfrag3::Level result;
  Serializer ser(decompressed.data(), decompressed.size());
  result.serialize(ser);
  return result;
}

Merger::Merger(tfrag3::Level& dst, const Options& options) : m_dst(dst), m_options(options) {
  for (size_t i = 0; i < m_dst.textures.size(); i++) {
    const auto& tex = m_dst.textures[i];
    m_tex_by_key[tex.debug_tpage_name + "/" + tex.debug_name] = (s32)i;
  }
  for (const auto& name : m_options.hidden_prototypes) {
    m_hidden_tags.insert(decompiler::collision_proto_tag(name));
  }
}

namespace {
/*!
 * Remove the vis groups of hidden prototypes from a TIE draw. The draw's indices are its runs (each
 * followed by a strip restart) then its plain indices, and its vis groups split that sequence in
 * order: the kept groups become plain indices. Returns the number of triangles removed.
 */
size_t remove_hidden_vis_groups(tfrag3::StripDraw& draw, const std::vector<bool>& hidden_proto) {
  bool any = false;
  for (const auto& grp : draw.vis_groups) {
    any |= grp.tie_proto_idx < hidden_proto.size() && hidden_proto[grp.tie_proto_idx];
  }
  if (!any) {
    return 0;
  }
  std::vector<u32> flat;
  for (const auto& run : draw.runs) {
    for (u32 i = 0; i < run.length; i++) {
      flat.push_back(run.vertex0 + i);
    }
    flat.push_back(UINT32_MAX);
  }
  flat.insert(flat.end(), draw.plain_indices.begin(), draw.plain_indices.end());
  size_t total = 0;
  for (const auto& grp : draw.vis_groups) {
    total += grp.num_inds;
  }
  ASSERT_MSG(total == flat.size(), "fr3 import: TIE vis groups don't match the draw's indices");

  std::vector<u32> kept;
  std::vector<tfrag3::StripDraw::VisGroup> groups;
  size_t pos = 0;
  size_t removed = 0;
  for (const auto& grp : draw.vis_groups) {
    if (grp.tie_proto_idx < hidden_proto.size() && hidden_proto[grp.tie_proto_idx]) {
      removed += grp.num_tris;
      pos += grp.num_inds;
      continue;
    }
    // never let a strip run on into the next kept group
    if (!kept.empty() && kept.back() != UINT32_MAX) {
      kept.push_back(UINT32_MAX);
      groups.back().num_inds++;
    }
    kept.insert(kept.end(), flat.begin() + pos, flat.begin() + pos + grp.num_inds);
    groups.push_back(grp);
    pos += grp.num_inds;
  }
  draw.runs.clear();
  draw.plain_indices = std::move(kept);
  draw.vis_groups = std::move(groups);
  draw.num_triangles -= std::min<u32>(draw.num_triangles, removed);
  return removed;
}

// MOD battlefront: the space triangles fill, as cells of this size (game units, 0.5 m); a point
// within one cell of a filled cell lies on them (about 1 m, the gap a collision mesh keeps from
// the drawn one). A footprint keeps the columns they fill, kFootCell (1 m) across.
constexpr float kShapeCell = 2048.f;
constexpr float kFootCell = 4096.f;

u64 shape_key(s64 x, s64 y, s64 z) {
  return ((u64)(x & 0x1fffff) << 42) | ((u64)(y & 0x1fffff) << 21) | (u64)(z & 0x1fffff);
}

s64 cell(float v, float size) {
  return (s64)std::floor(v / size);
}

/*!
 * MOD battlefront: call F(vis group index, a, b, c) for each triangle of DRAW, as vertex indices
 * in its winding: its runs (each followed by a strip restart when STRIPS) then its plain indices,
 * split in order by its vis groups (-1 past them). In a strip every other triangle is turned back;
 * STRIPS false: the indices are a plain list of triples.
 */
template <typename F>
void for_each_triangle(const tfrag3::StripDraw& draw, bool strips, F&& f) {
  std::vector<u32> flat;
  for (const auto& run : draw.runs) {
    for (u32 i = 0; i < run.length; i++) {
      flat.push_back(run.vertex0 + i);
    }
    if (strips) {
      flat.push_back(UINT32_MAX);
    }
  }
  flat.insert(flat.end(), draw.plain_indices.begin(), draw.plain_indices.end());
  std::vector<int> group_at(flat.size(), -1);
  size_t pos = 0;
  for (size_t g = 0; g < draw.vis_groups.size(); g++) {
    for (u32 k = 0; k < draw.vis_groups[g].num_inds && pos < flat.size(); k++) {
      group_at[pos++] = (int)g;
    }
  }
  size_t strip_start = 0;
  for (size_t i = 0; i + 2 < flat.size(); i += strips ? 1 : 3) {
    const u32 a = flat[i], b = flat[i + 1], c = flat[i + 2];
    if (a == UINT32_MAX) {
      strip_start = i + 1;
      continue;
    }
    if (b == UINT32_MAX || c == UINT32_MAX) {
      continue;
    }
    if (strips && ((i - strip_start) & 1)) {
      f(group_at[i], b, a, c);
    } else {
      f(group_at[i], a, b, c);
    }
  }
}

/*!
 * MOD battlefront: fill SHAPE with the cells triangle P0 P1 P2 passes through, sampled every eighth
 * of a meter or so, and FOOT, if given, with its columns.
 */
void add_triangle_cells(const math::Vector3f& p0,
                        const math::Vector3f& p1,
                        const math::Vector3f& p2,
                        std::unordered_set<u64>& shape,
                        std::unordered_set<u64>* foot) {
  const math::Vector3f e1 = p1 - p0;
  const math::Vector3f e2 = p2 - p0;
  const float edge = std::max({e1.length(), e2.length(), (e2 - e1).length()});
  const int n = std::max(1, (int)std::ceil(edge / (kShapeCell / 4)));
  for (int u = 0; u <= n; u++) {
    for (int v = 0; u + v <= n; v++) {
      const math::Vector3f p = p0 + e1 * ((float)u / n) + e2 * ((float)v / n);
      shape.insert(shape_key(cell(p.x(), kShapeCell), cell(p.y(), kShapeCell),
                             cell(p.z(), kShapeCell)));
      if (foot) {
        foot->insert(shape_key(cell(p.x(), kFootCell), 0, cell(p.z(), kFootCell)));
      }
    }
  }
}

/*!
 * MOD battlefront: call F(prototype index, a, b, c) for each triangle of TIE tree TREE's static
 * draws, as positions (game units). Unpacks a copy of the tree.
 */
template <typename F>
void for_each_tie_triangle(const tfrag3::TieTree& tree, F&& f) {
  tfrag3::TieTree copy = tree;
  copy.unpack();
  const auto& verts = copy.unpacked.vertices;
  const auto pos = [&](u32 i) { return math::Vector3f(verts[i].x, verts[i].y, verts[i].z); };
  for (const auto& draw : copy.static_draws) {
    for_each_triangle(draw, copy.use_strips, [&](int g, u32 a, u32 b, u32 c) {
      if (g >= 0 && a < verts.size() && b < verts.size() && c < verts.size()) {
        f(draw.vis_groups[g].tie_proto_idx, pos(a), pos(b), pos(c));
      }
    });
  }
}

/*!
 * MOD battlefront: whether triangle A B C lies in one of BOXES (min corner, max corner): its middle
 * across (x, z), its highest corner in height. Ground lying under a box's bottom stays, a wall
 * reaching down into it goes.
 */
bool in_boxes(const std::vector<std::pair<math::Vector3f, math::Vector3f>>& boxes,
              const math::Vector3f& a,
              const math::Vector3f& b,
              const math::Vector3f& c) {
  const math::Vector3f mid = (a + b + c) / 3.f;
  const float top = std::max({a.y(), b.y(), c.y()});
  for (const auto& [lo, hi] : boxes) {
    if (mid.x() >= lo.x() && mid.z() >= lo.z() && mid.x() <= hi.x() && mid.z() <= hi.z() &&
        top >= lo.y() && top <= hi.y()) {
      return true;
    }
  }
  return false;
}

/*!
 * MOD battlefront: remove from tfrag tree TREE (unpacked) the triangles lying in BOXES (in_boxes). A draw that loses some gets plain indices: each kept triangle a strip of its own (or a
 * triple), in its vis group. Returns the number of triangles removed.
 */
size_t clear_tfrag_boxes(tfrag3::TfragTree& tree,
                         const std::vector<std::pair<math::Vector3f, math::Vector3f>>& boxes) {
  const auto& verts = tree.unpacked.vertices;
  const auto pos = [&](u32 i) { return math::Vector3f(verts[i].x, verts[i].y, verts[i].z); };
  size_t removed = 0;
  for (auto& draw : tree.draws) {
    const size_t groups = std::max<size_t>(1, draw.vis_groups.size());
    std::vector<std::vector<u32>> kept(groups);
    std::vector<u32> kept_tris(groups);
    size_t gone = 0;
    for_each_triangle(draw, tree.use_strips, [&](int g, u32 a, u32 b, u32 c) {
      if (a == b || b == c || a == c) {
        return;  // a strip's stitch, draws nothing
      }
      if (in_boxes(boxes, pos(a), pos(b), pos(c))) {
        gone++;
        return;
      }
      const size_t k = g < 0 ? groups - 1 : (size_t)g;
      kept[k].insert(kept[k].end(), {a, b, c});
      if (tree.use_strips) {
        kept[k].push_back(UINT32_MAX);
      }
      kept_tris[k]++;
    });
    if (!gone) {
      continue;
    }
    removed += gone;
    draw.runs.clear();
    draw.plain_indices.clear();
    draw.num_triangles = 0;
    for (size_t k = 0; k < groups; k++) {
      draw.plain_indices.insert(draw.plain_indices.end(), kept[k].begin(), kept[k].end());
      draw.num_triangles += kept_tris[k];
      if (k < draw.vis_groups.size()) {
        draw.vis_groups[k].num_inds = kept[k].size();
        draw.vis_groups[k].num_tris = kept_tris[k];
      }
    }
  }
  return removed;
}

/*!
 * MOD battlefront: whether point P lies within one cell of SHAPE across and REACH_Y cells up or
 * down.
 */
bool on_shape(const std::unordered_set<u64>& shape, const math::Vector3f& p, s64 reach_y) {
  const s64 x = (s64)std::floor(p.x() / kShapeCell), y = (s64)std::floor(p.y() / kShapeCell),
            z = (s64)std::floor(p.z() / kShapeCell);
  for (s64 dx = -1; dx <= 1; dx++) {
    for (s64 dy = -reach_y; dy <= reach_y; dy++) {
      for (s64 dz = -1; dz <= 1; dz++) {
        if (shape.count(shape_key(x + dx, y + dy, z + dz))) {
          return true;
        }
      }
    }
  }
  return false;
}

/*!
 * MOD battlefront: whether point P lies within REACH columns of footprint FOOT across.
 */
bool near_footprint(const std::unordered_set<u64>& foot, const math::Vector3f& p, s64 reach) {
  const s64 x = cell(p.x(), kFootCell), z = cell(p.z(), kFootCell);
  for (s64 dx = -reach; dx <= reach; dx++) {
    for (s64 dz = -reach; dz <= reach; dz++) {
      if (foot.count(shape_key(x + dx, 0, z + dz))) {
        return true;
      }
    }
  }
  return false;
}

std::vector<bool> hidden_mask(const std::vector<std::string>& proto_names,
                              const std::unordered_set<std::string>& hidden) {
  std::vector<bool> result(proto_names.size());
  for (size_t i = 0; i < proto_names.size(); i++) {
    result[i] = hidden.count(proto_names[i]) != 0;
  }
  return result;
}
}  // namespace

s32 Merger::remap_texture(const tfrag3::Level& src, s32 src_idx, std::vector<s32>& cache) {
  if (src_idx < 0) {
    // animated texture slot of the source game. Slot numbers are game-specific, so there is no
    // meaningful equivalent in the destination game: use the slot's source texture, still (the
    // slot "waterfall-dest" animates "waterfall"), or the output texture itself, else the first
    // texture of the level.
    m_stats.anim_slot_draws++;
    const size_t slot = (size_t)(-src_idx - 1);
    src_idx = 0;
    if (slot < m_options.anim_slot_names.size()) {
      std::string name = m_options.anim_slot_names[slot];
      const std::string dest_suffix = "-dest";
      const std::string base = name.size() > dest_suffix.size() &&
                                       name.compare(name.size() - dest_suffix.size(),
                                                    dest_suffix.size(), dest_suffix) == 0
                                   ? name.substr(0, name.size() - dest_suffix.size())
                                   : name;
      s32 found = -1;
      for (const auto& wanted : {base, name}) {
        for (size_t i = 0; i < src.textures.size() && found < 0; i++) {
          if (src.textures[i].debug_name == wanted) {
            found = (s32)i;
          }
        }
      }
      if (found >= 0) {
        src_idx = found;
        m_stats.anim_slot_draws_mapped++;
      }
    }
  }
  ASSERT((size_t)src_idx < src.textures.size());
  if (cache[src_idx] >= 0) {
    return cache[src_idx];
  }
  const auto& tex = src.textures[src_idx];
  const auto key = tex.debug_tpage_name + "/" + tex.debug_name;
  const auto it = m_tex_by_key.find(key);
  s32 result;
  if (it != m_tex_by_key.end()) {
    result = it->second;
    m_stats.textures_deduplicated++;
  } else {
    result = (s32)m_dst.textures.size();
    auto& added = m_dst.textures.emplace_back(tex);
    // combo ids are the source game's tpage ids: never let them clobber destination textures in
    // the shared texture pool. Level-local lookups by index are all the render trees need.
    added.load_to_pool = false;
    m_tex_by_key[key] = result;
    m_stats.textures_added++;
  }
  cache[src_idx] = result;
  return result;
}

void Merger::merge(const tfrag3::Level& src) {
  m_stats.levels++;
  std::vector<s32> tex_cache(src.textures.size(), -1);

  // MOD battlefront: the space the TIE prototypes of hidden_collision_prototypes fill in this
  // level (its geom 0 trees, the most detailed: the others draw the same prototypes farther away),
  // and its footprint
  std::unordered_set<u64> hidden_shape, footprint;
  if (!m_options.hidden_collision_prototypes.empty() && m_options.hidden_collision_reach_y > 0) {
    for (const auto& tree : src.tie_trees[0]) {
      const auto hidden = hidden_mask(tree.proto_names, m_options.hidden_collision_prototypes);
      if (std::find(hidden.begin(), hidden.end(), true) != hidden.end()) {
        for_each_tie_triangle(tree, [&](u32 proto, const math::Vector3f& a,
                                        const math::Vector3f& b, const math::Vector3f& c) {
          if (proto < hidden.size() && hidden[proto]) {
            add_triangle_cells(a, b, c, hidden_shape, &footprint);
          }
        });
      }
    }
  }
  // MOD battlefront: what stays drawn near that footprint (TIE of the other prototypes, tfrag out
  // of clear_boxes): the level collision there that nothing of it backs is invisible
  const bool find_invisible = !footprint.empty() && m_options.hidden_collision_invisible_reach > 0;
  const s64 invisible_reach =
      (s64)std::ceil(m_options.hidden_collision_invisible_reach / kFootCell);
  std::unordered_set<u64> kept_shape;
  const auto keep_if_near = [&](const math::Vector3f& a, const math::Vector3f& b,
                                const math::Vector3f& c) {
    // reach and 4 m more, by any corner or the middle: a big triangle backs its collision far off
    const s64 r = invisible_reach + 4;
    if (near_footprint(footprint, a, r) || near_footprint(footprint, b, r) ||
        near_footprint(footprint, c, r) || near_footprint(footprint, (a + b + c) / 3.f, r)) {
      add_triangle_cells(a, b, c, kept_shape, nullptr);
    }
  };
  if (find_invisible && m_options.tie) {
    for (const auto& tree : src.tie_trees[0]) {
      const auto hidden = hidden_mask(tree.proto_names, m_options.hidden_prototypes);
      for_each_tie_triangle(tree, [&](u32 proto, const math::Vector3f& a, const math::Vector3f& b,
                                      const math::Vector3f& c) {
        if (proto >= hidden.size() || !hidden[proto]) {
          keep_if_near(a, b, c);
        }
      });
    }
  }

  if (m_options.tfrag) {
    for (int geom = 0; geom < tfrag3::TFRAG_GEOS; geom++) {
      for (const auto& tree : src.tfrag_trees[geom]) {
        // the Jak 3 renderer only draws these kinds. Lowres trees would overlap the normal ones.
        if (tree.kind != tfrag3::TFragmentTreeKind::NORMAL &&
            tree.kind != tfrag3::TFragmentTreeKind::TRANS &&
            tree.kind != tfrag3::TFragmentTreeKind::WATER) {
          m_stats.tfrag_trees_skipped++;
          continue;
        }
        auto& out = m_dst.tfrag_trees[geom].emplace_back(tree);
        for (auto& draw : out.draws) {
          draw.tree_tex_id = remap_texture(src, draw.tree_tex_id, tex_cache);
        }
        // MOD battlefront: clear_boxes, then what stays backs the collision near the footprint
        if (!m_options.clear_boxes.empty() || find_invisible) {
          out.unpack();
          m_stats.cleared_tfrag_tris += clear_tfrag_boxes(out, m_options.clear_boxes);
          if (find_invisible) {
            const auto& verts = out.unpacked.vertices;
            const auto pos = [&](u32 i) {
              return math::Vector3f(verts[i].x, verts[i].y, verts[i].z);
            };
            for (const auto& draw : out.draws) {
              for_each_triangle(draw, out.use_strips, [&](int, u32 a, u32 b, u32 c) {
                keep_if_near(pos(a), pos(b), pos(c));
              });
            }
          }
          out.unpacked.vertices = {};
          out.unpacked.indices = {};
        }
        m_stats.tfrag_trees++;
      }
    }
  }

  if (m_options.tie) {
    for (int geom = 0; geom < tfrag3::TIE_GEOS; geom++) {
      for (const auto& tree : src.tie_trees[geom]) {
        auto& out = m_dst.tie_trees[geom].emplace_back(tree);
        const auto hidden = hidden_mask(out.proto_names, m_options.hidden_prototypes);
        for (auto& draw : out.static_draws) {
          draw.tree_tex_id = remap_texture(src, draw.tree_tex_id, tex_cache);
          m_stats.hidden_proto_tris += remove_hidden_vis_groups(draw, hidden);
        }
        for (auto& draw : out.instanced_wind_draws) {
          draw.tree_tex_id = remap_texture(src, draw.tree_tex_id, tex_cache);
        }
        // proto visibility masks are sent by the GOAL side of the level that owns the protos.
        // A custom level has no such protos, so leave every proto visible.
        out.has_per_proto_visibility_toggle = false;
        m_stats.tie_trees++;
      }
    }
  }

  if (m_options.shrub) {
    for (const auto& tree : src.shrub_trees) {
      auto& out = m_dst.shrub_trees.emplace_back(tree);
      const auto hidden = hidden_mask(out.proto_names, m_options.hidden_prototypes);
      for (auto& draw : out.static_draws) {
        draw.tree_tex_id = remap_texture(src, (s32)draw.tree_tex_id, tex_cache);
        if (draw.proto_idx < hidden.size() && hidden[draw.proto_idx]) {
          m_stats.hidden_proto_tris += draw.num_triangles;
          draw.num_indices = 0;
          draw.num_triangles = 0;
        }
      }
      // MOD battlefront: a strip (Jak 2's stains and blotches are shrubs, a strip each) with half
      // its corners or more on the hidden TIE prototypes' triangles and less than half on what
      // stays drawn was stuck on them: it would float. Its indices become restarts.
      if (find_invisible) {
        out.unpack();
        const auto& sv = out.unpacked.vertices;
        for (auto& draw : out.static_draws) {
          const size_t end = draw.first_index_index + draw.num_indices;
          size_t start = draw.first_index_index;
          for (size_t i = start; i <= end; i++) {
            if (i < end && out.indices[i] != UINT32_MAX) {
              continue;
            }
            // the strip [start, i)
            size_t n = 0, on_hidden = 0, backed = 0;
            for (size_t j = start; j < i; j++) {
              if (out.indices[j] < sv.size()) {
                const auto& v = sv[out.indices[j]];
                const math::Vector3f p(v.x, v.y, v.z);
                n++;
                on_hidden += on_shape(hidden_shape, p, 1);
                backed += on_shape(kept_shape, p, 1);
              }
            }
            if (n >= 3 && 2 * on_hidden >= n && 2 * backed < n) {
              std::fill(out.indices.begin() + start, out.indices.begin() + i, UINT32_MAX);
              m_stats.hidden_decal_tris += n - 2;
              draw.num_triangles -= std::min<u32>(draw.num_triangles, (u32)(n - 2));
            }
            start = i + 1;
          }
        }
        out.unpacked.vertices = {};
      }
      out.has_per_proto_visibility_toggle = false;
      m_stats.shrub_trees++;
    }
  }

  if (m_options.collision) {
    const auto& verts = src.collision.vertices;
    bool tagged = false;
    for (const auto& v : verts) {
      tagged |= v.pad2 != 0;
    }
    bool has_tie = false;
    for (const auto& geom : src.tie_trees) {
      has_tie |= !geom.empty();
    }
    if (has_tie && !tagged && !m_hidden_tags.empty()) {
      m_stats.untagged_collision_levels++;
    }
    for (size_t i = 0; i + 2 < verts.size(); i += 3) {
      if (verts[i].pad2 && m_hidden_tags.count(verts[i].pad2)) {
        m_stats.hidden_proto_collision_tris++;
        continue;
      }
      const math::Vector3f a(verts[i].x, verts[i].y, verts[i].z);
      const math::Vector3f b(verts[i + 1].x, verts[i + 1].y, verts[i + 1].z);
      const math::Vector3f c(verts[i + 2].x, verts[i + 2].y, verts[i + 2].z);
      const math::Vector3f mid = (a + b + c) / 3.f;
      const math::Vector3f points[7] = {a, b, c, (a + b) * 0.5f, (b + c) * 0.5f, (a + c) * 0.5f,
                                        mid};
      // MOD battlefront: architecture left out with clear_boxes (the level's own collision: a
      // prop's, tagged, stays with the prop)
      if (!verts[i].pad2 && in_boxes(m_options.clear_boxes, a, b, c)) {
        m_stats.cleared_collision_tris++;
        continue;
      }
      // MOD battlefront: the level's own collision (no prototype tag) whose corners, edge middles
      // and middle all lie on the hidden prototypes' triangles (hidden_collision_reach_y up or
      // down), its middle above hidden_collision_min_y, was theirs: Jak 2 keeps the collision of
      // some props (a road's deck, its rails) in the level's mesh.
      if (!verts[i].pad2 && !hidden_shape.empty() && mid.y() > m_options.hidden_collision_min_y) {
        const s64 reach =
            std::max<s64>(1, (s64)std::ceil(m_options.hidden_collision_reach_y / kShapeCell));
        if (std::all_of(std::begin(points), std::end(points),
                        [&](const math::Vector3f& p) { return on_shape(hidden_shape, p, reach); })) {
          m_stats.hidden_shape_collision_tris++;
          continue;
        }
      }
      // MOD battlefront: and near them, what nothing drawn backs (2 of its 7 points at most) and
      // the walls only vehicles collide with (pat-surface, alike in Jak 2 and Jak 3: nojak bit 4
      // set, nopilot bit 6 clear), a hover lane's
      const bool vehicles_only = (verts[i].pat & (1u << 4)) && !(verts[i].pat & (1u << 6));
      if (!verts[i].pad2 && find_invisible && mid.y() > m_options.hidden_collision_min_y &&
          near_footprint(footprint, mid, invisible_reach) &&
          (vehicles_only ||
           std::count_if(std::begin(points), std::end(points), [&](const math::Vector3f& p) {
             return on_shape(kept_shape, p, 1);
           }) <= 2)) {
        m_stats.invisible_collision_tris++;
        continue;
      }
      if (m_options.clip_collision) {
        math::Vector3f lo(verts[i].x, verts[i].y, verts[i].z);
        math::Vector3f hi = lo;
        for (int j = 1; j < 3; j++) {
          const math::Vector3f p(verts[i + j].x, verts[i + j].y, verts[i + j].z);
          lo.min_in_place(p);
          hi.max_in_place(p);
        }
        bool outside = false;
        for (int axis = 0; axis < 3; axis++) {
          outside |=
              hi[axis] < m_options.collision_min[axis] || lo[axis] > m_options.collision_max[axis];
        }
        if (outside) {
          m_stats.collision_tris_clipped++;
          continue;
        }
      }
      m_dst.collision.vertices.insert(m_dst.collision.vertices.end(), verts.begin() + i,
                                      verts.begin() + i + 3);
      m_stats.collision_tris++;
    }
  }
}

}  // namespace fr3_import
