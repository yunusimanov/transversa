# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-04

### Added

- `Hypergraph`: vertices with any hashable labels, repeated edges,
  minimization, transversal checks and a plain text format.
- `minimal_transversals`: output-sensitive enumeration with MMCS
  (Murakami and Uno), Fredman-Khachiyan incremental dualization and Berge's
  algorithm, with size bounds and limits.
- `is_dual`: Fredman-Khachiyan duality test that returns a missing minimal
  transversal or an extra edge as a certificate.
- `minimum_transversal`, `transversal_number` and `enumeration_profile`.
- `transversal_polynomial`, `minimal_transversal_polynomial` and the
  `Polynomial` class.
- Graph domination through closed neighbourhood hypergraphs:
  `minimal_dominating_sets`, `minimal_total_dominating_sets`,
  `domination_number`, `domination_polynomial`,
  `total_domination_polynomial` and `vertex_cover_polynomial`.
- Certified recognition: `is_beta_acyclic` (beta-elimination order or
  beta-cycle), `is_chordal` (perfect elimination ordering or hole) and
  `is_strongly_chordal` (simple elimination ordering, hole or neighbourhood
  beta-cycle), each with an independent `verify` method.
- NetworkX integration: every graph function accepts NetworkX graphs, and
  `transversa.convert` converts to and from incidence graphs.
- `transversa` command line interface with `dualize`, `dual-check`,
  `dominate` and `recognize`.
- Generators for matchings, complete uniform hypergraphs, the Fano plane,
  threshold dual pairs, random hypergraphs and suns.

[Unreleased]: https://github.com/yunusimanov/transversa/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yunusimanov/transversa/releases/tag/v0.1.0
