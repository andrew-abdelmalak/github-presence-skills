<!--
Related projects block for github-repo-family.
Insert the block below (from the start marker to the end marker) into each family member's README.
- In each copy, bold the current repository's row name instead of linking it, and add "(this repository)".
- Keep the same rows, in the same order, in every copy.
- On later runs, replace only the content between the markers.
- If the family topic is shared with unrelated repositories, link https://github.com/search?q=user%3A{{OWNER}}+topic%3A{{FAMILY_TOPIC}}&type=repositories instead of the topic page.
Delete this comment before inserting.
-->
<!-- related-projects:start -->
## Related projects

{{FAMILY_NAME}} is a family of {{N}} projects{{OPTIONAL_TAGLINE}}:

| Project | What it is |
|---|---|
| [{{REPO_1}}](https://github.com/{{OWNER}}/{{REPO_1}}) | {{DESCRIPTION_1}} |
| **{{CURRENT_REPO}}** (this repository) | {{CURRENT_DESCRIPTION}} |
| [{{REPO_3}}](https://github.com/{{OWNER}}/{{REPO_3}}) | {{DESCRIPTION_3}} |

See all of them under the [`{{FAMILY_TOPIC}}`](https://github.com/topics/{{FAMILY_TOPIC}}) topic.
<!-- related-projects:end -->
