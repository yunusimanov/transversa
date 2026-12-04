from __future__ import annotations

import pytest

from transversa import Hypergraph
from transversa.exceptions import ValidationError


def test_basic_properties():
    h = Hypergraph([{1, 2}, {2, 3, 4}, {1, 2}], vertices=[0])
    assert h.vertices == (0, 1, 2, 3, 4)
    assert h.n_vertices == 5
    assert h.n_edges == len(h) == 3
    assert h.rank == 3
    assert h.degree(2) == 3
    assert h.degree(0) == 0
    assert h.incident_edges(3) == [frozenset({2, 3, 4})]
    assert not h.is_simple()
    assert h.minimize().is_simple()
    assert {1, 2} in h
    assert {1, 3} not in h
    assert "ab" not in h
    assert 5 not in h
    assert repr(h) == "Hypergraph(n_vertices=5, n_edges=3)"


def test_vertex_order_is_deterministic_for_sets():
    h = Hypergraph([{"c", "a", "b"}])
    assert h.vertices == ("a", "b", "c")
    mixed = Hypergraph([{1, "a"}])
    assert set(mixed.vertices) == {1, "a"}
    assert Hypergraph([[3, 1, 2]]).vertices == (3, 1, 2)
    assert Hypergraph([iter([2, 1])]).edges == (frozenset({1, 2}),)


def test_transversal_checks():
    h = Hypergraph([{1, 2}, {2, 3}, {3, 4}])
    assert h.is_transversal({2, 3})
    assert not h.is_transversal({1, 4})
    assert h.is_minimal_transversal({1, 3})
    assert not h.is_minimal_transversal({1, 2, 3})
    assert not h.is_minimal_transversal({1})


def test_equality_and_hash():
    a = Hypergraph([{1, 2}, {2, 3}])
    b = Hypergraph([[3, 2], [2, 1]])
    assert a == b
    assert hash(a) == hash(b)
    assert a != Hypergraph([{1, 2}, {2, 3}, {2, 3}])
    assert a != Hypergraph([{1, 2}, {2, 3}], vertices=[9])
    assert a.__eq__(5) is NotImplemented


def test_dual_is_involution_on_simple_hypergraphs():
    h = Hypergraph([{1, 2}, {2, 3}, {3, 4, 5}])
    assert h.dual().dual() == h


def test_empty_cases():
    assert Hypergraph().dual() == Hypergraph([set()])
    assert Hypergraph([set()]).dual() == Hypergraph([], vertices=[])
    assert Hypergraph().rank == 0


@pytest.mark.parametrize(
    ("edges", "message"),
    [
        ("abc", "string"),
        (["ab"], "string"),
        ([1, 2], "iterable"),
        ([[[1], 2]], "hashables"),
    ],
)
def test_invalid_edges(edges, message):
    with pytest.raises(ValidationError, match=message):
        Hypergraph(edges)


def test_invalid_vertices():
    with pytest.raises(ValidationError, match="string"):
        Hypergraph([], vertices="ab")
    h = Hypergraph([{1, 2}])
    with pytest.raises(ValidationError, match="not a vertex"):
        h.is_transversal({7})
    with pytest.raises(ValidationError, match="string"):
        h.is_transversal("1")
    with pytest.raises(ValidationError, match="hashable"):
        h.is_transversal([[1]])


def test_text_round_trip(tmp_path):
    text = "# a comment\na b\n\nb, c  # trailing\n{}\n"
    h = Hypergraph.from_text(text)
    assert h.vertices == ("a", "b", "c")
    assert h.edges == (frozenset("ab"), frozenset("bc"), frozenset())
    path = tmp_path / "h.txt"
    h.write(path)
    assert Hypergraph.read(path) == h
    assert Hypergraph().to_text() == ""
