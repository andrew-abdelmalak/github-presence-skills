// CI check: the OpenCode plugin registers one complete skill per folder in skills/.
import assert from "node:assert/strict"
import { existsSync, readdirSync } from "node:fs"
import plugin from "../opencode/index.mjs"

const added = []
await plugin.setup({ skill: { transform: async (fn) => fn({ add: (skill) => added.push(skill) }) } })
const folders = readdirSync(new URL("../skills/", import.meta.url))
assert.deepEqual(added.map((s) => s.id).sort(), folders.sort())
for (const skill of added) {
  assert.equal(skill.name, skill.id)
  assert.ok(skill.description.length > 20 && !skill.description.startsWith('"'), skill.id)
  assert.ok(skill.content.trim() && existsSync(skill.path), skill.id)
}
console.log(`${added.length} skills registered`)
