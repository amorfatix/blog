import json
import subprocess
from pathlib import Path

SQL = r"""
SELECT json_build_object(
  'options', (SELECT json_object_agg(name, value) FROM typecho_options WHERE "user" = 0 AND name IN ('title', 'description', 'siteUrl', 'keywords', 'timezone')),
  'contents', (
    SELECT json_agg(row_to_json(t) ORDER BY t.cid) FROM (
      SELECT c.cid, c.title, c.slug, c.created, c.modified, c.text, c.type, c.status, c."commentsNum", c."allowComment",
        COALESCE((SELECT json_agg(json_build_object('name', m.name, 'slug', m.slug, 'type', m.type))
                  FROM typecho_relationships r
                  JOIN typecho_metas m ON r.mid = m.mid
                  WHERE r.cid = c.cid), '[]'::json) AS metas
      FROM typecho_contents c
      WHERE c.type IN ('post', 'page')
    ) t
  ),
  'comments', (
    SELECT json_agg(row_to_json(cm) ORDER BY cm.created) FROM (
      SELECT coid, cid, created, author, url, text, type, status, parent
      FROM typecho_comments
      WHERE status = 'approved'
    ) cm
  )
);
"""


def main() -> None:
    cmd = [
        "ssh",
        "-T",
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=10",
        "ali_ecs",
        "docker exec -i typecho-db psql -U typecho -d typecho -t -A",
    ]
    res = subprocess.run(cmd, input=SQL.encode("utf-8"), capture_output=True, check=True)
    data = json.loads(res.stdout.decode("utf-8").strip())
    out_path = Path(r"C:\Users\DELL\strangeloop-blog\migration\typecho_export.json")
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("options:", data["options"])
    print("contents:", len(data["contents"]), "comments:", len(data["comments"]))


if __name__ == "__main__":
    main()
