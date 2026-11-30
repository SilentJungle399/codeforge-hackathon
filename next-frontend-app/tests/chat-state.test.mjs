import test from "node:test";
import assert from "node:assert/strict";
import { addTurn, appendAssistantDelta, finishAssistantMessage, requireHumanAssistance, setFieldMessages, setFormValue } from "../lib/chat-state.mjs";

test("form values survive edits to another field and stage changes", () => {
  const firstStage = setFormValue({}, "full_name", "A. Customer");
  const nextStage = setFormValue(firstStage, "policy_type", "individual");
  assert.deepEqual(nextStage, { full_name: "A. Customer", policy_type: "individual" });
});

test("field conversations remain isolated while switching active fields", () => {
  const policyChat = addTurn([], "m1", "What does this field mean?");
  const chats = setFieldMessages({}, "policy_type", policyChat);
  const switched = setFieldMessages(chats, "sum_insured", addTurn([], "m2", "What is this amount?"));
  assert.equal(switched.policy_type.length, 2);
  assert.equal(switched.sum_insured.length, 2);
  assert.notEqual(switched.policy_type[0].text, switched.sum_insured[0].text);
});

test("stream deltas append only to their assistant message and preserve the user turn", () => {
  const turn = addTurn([], "m1", "Explain this");
  const first = appendAssistantDelta(turn, "m1", "A streamed ");
  const second = appendAssistantDelta(first, "m1", "answer.");
  assert.equal(second[0].text, "Explain this");
  assert.equal(second[1].text, "A streamed answer.");
});

test("completion stores backend sources and needs-human state remains explicit", () => {
  const turn = addTurn([], "m1", "Can you explain?");
  const withSource = finishAssistantMessage(appendAssistantDelta(turn, "m1", "Grounded."), "m1", [{ source_id: "source-1", title: "Approved source" }]);
  assert.equal(withSource[1].sources[0].source_id, "source-1");
  const limited = requireHumanAssistance(turn, "m1", "I cannot answer this reliably.");
  assert.equal(limited[1].needsHuman, true);
  assert.equal(limited[1].text, "I cannot answer this reliably.");
});
