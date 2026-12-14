import { test } from "node:test";
import assert from "node:assert/strict";
import { capitalize } from "../src/text.ts";

test("capitalize", () => {
  assert.equal(capitalize("hello"), "Hello");
});
