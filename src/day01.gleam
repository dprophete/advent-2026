import gleam/dict.{type Dict}
import gleam/int
import gleam/list
import gleam/option
import gleam/string
import utils.{pp_day, time_it}

fn parse_content(content: String) -> List(Int) {
  content
  |> string.split("\n")
  |> list.filter_map(int.parse)
}

// --------------------------------------------------------------------------------
// p1
// --------------------------------------------------------------------------------

pub fn p1(content) -> Int {
  let lines = parse_content(content)
  lines
  |> list.fold(dict.new(), fn(acc: Dict(Int, Int), el: Int) {
    acc |> dict.upsert(el, fn(count) { option.unwrap(count, 0) + 1 })
  })
  |> dict.to_list()
  |> list.sort(fn(a, b) { int.compare(b.1, a.1) })
  |> list.map(fn(x) { x.0 })
  |> list.take(3)
  |> utils.list_product()
}

// --------------------------------------------------------------------------------
// p2
// --------------------------------------------------------------------------------

pub fn p2(content) -> Int {
  let lines = parse_content(content)
  lines
  |> list.fold(dict.new(), fn(acc: Dict(Int, Int), el: Int) {
    acc |> dict.upsert(el, fn(count) { option.unwrap(count, 0) + 1 })
  })
  |> dict.to_list()
  |> list.sort(fn(a, b) { int.compare(a.1, b.1) })
  |> list.map(fn(x) { x.0 })
  |> list.take(3)
  |> utils.list_product()
}

// --------------------------------------------------------------------------------
// main
// --------------------------------------------------------------------------------

pub fn main() {
  pp_day("Day 1: Dusty Shed")
  assert time_it(p1, "p1", "data/01_sample.txt") == 186_276
  assert time_it(p1, "p1", "data/01_input.txt") == 64_195_560
  assert time_it(p2, "p2", "data/01_sample.txt") == 193_050
  assert time_it(p2, "p2", "data/01_input.txt") == 294_123_312
}
