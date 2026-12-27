// OpenCode plugin: registers every skill in ../skills. No dependencies.
import { readdirSync, readFileSync } from "node:fs"
import { fileURLToPath } from "node:url"

const root = fileURLToPath(new URL("../skills/", import.meta.url))

// The skills use flat frontmatter: single-line values, optionally double-quoted.
function readSkill(id) {
  const path = `${root}${id}/SKILL.md`
  const match = readFileSync(path, "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/)
  const field = (key) => {
    const value = match?.[1].match(new RegExp(`^${key}: *(.+?) *$`, "m"))?.[1]
    return value?.startsWith('"') ? JSON.parse(value) : value
  }
  const name = field("name")
  const description = field("description")
  if (!name || !description) throw new Error(`${path}: missing name or description`)
  return { id, name, description, path, content: match[2] }
}

export default {
  id: "github-presence-skills",
  async setup(ctx) {
    const skills = readdirSync(root, { withFileTypes: true })
      .filter((entry) => entry.isDirectory())
      .map((entry) => readSkill(entry.name))
    await ctx.skill.transform((editor) => {
      for (const skill of skills) editor.add(skill)
    })
  },
}
