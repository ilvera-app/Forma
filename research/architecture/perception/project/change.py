from pathlib import Path

def edit(root):
    p=root/'flaskr/schema.sql'
    s=p.read_text().replace('DROP TABLE IF EXISTS user;', 'DROP TABLE IF EXISTS receipt;\nDROP TABLE IF EXISTS user;')
    s=s.replace('  title TEXT','  revision INTEGER NOT NULL DEFAULT 0,\n  title TEXT')
    p.write_text(s+"""
CREATE TABLE receipt (
  author_id INTEGER NOT NULL,
  post_id INTEGER NOT NULL,
  digest TEXT NOT NULL,
  submission TEXT NOT NULL,
  revision INTEGER NOT NULL,
  PRIMARY KEY (author_id, post_id, submission)
);
""")
    p=root/'flaskr/templates/blog/update.html'
    p.write_text(p.read_text().replace('    <label for="title">','''    <input type="hidden" name="revision" value="{{ post['revision'] }}">
    <input type="hidden" name="submission" value="{{ submission }}">
    <label for="title">'''))
    p=root/'flaskr/blog.py'
    s='import hashlib, json, secrets\n'+p.read_text().replace('p.id, title, body, created, author_id, username','p.id, title, body, created, author_id, username, revision')
    start=s.index('            db.execute(',s.index('def update(id):'))
    end=s.index('@bp.route',start)
    p.write_text(s[:start]+'''            base = request.form.get("revision", type=int)
            token = request.form.get("submission")
            if base is None or not token or not 0 <= base < 2**63 - 1:
                abort(409, "Missing edit context. Review before saving.")
            owner = g.user["id"]
            with db:
                result = db.execute(
                    "UPDATE post SET title = ?, body = ?, revision = revision + 1"
                    " WHERE id = ? AND author_id = ? AND revision = ?",
                    (title, body, id, owner, base),
                )
                if result.rowcount != 1:
                    abort(409, "Newer edit detected. Review before saving.")
                added = db.execute(
                    "INSERT OR IGNORE INTO receipt VALUES (?, ?, ?, ?, ?)",
                    (owner, id, hashlib.sha256(json.dumps([base, title, body]).encode()).hexdigest(), token, base + 1),
                )
                if added.rowcount != 1:
                    abort(409, "Submission already used. Review before saving.")
            return redirect(url_for("blog.index"))

    return render_template("blog/update.html", post=post, submission=secrets.token_hex(16))


@bp.get("/<int:id>/receipt/<submission>")
@login_required
def receipt(id, submission):
    row = get_db().execute(
        "SELECT revision FROM receipt WHERE author_id = ? AND post_id = ? AND submission = ? AND digest = ?",
        (g.user["id"], id, submission, request.args.get("digest")),
    ).fetchone()
    if row is None:
        return "Save unconfirmed", 404
    return f"Saved revision {row[0]}"


'''+s[end:])
    # A validation error must never silently rebase an older edit.
    s=p.read_text()
    start=s.index('def update(id):')
    p.write_text(s[:start]+s[start:].replace('            flash(error)','''            flash(error)
            return render_template("blog/update.html", post=dict(post, revision=request.form.get("revision", "")),
                                   submission=request.form.get("submission", ""))''',1))

def migrate_test(root):
    p=root/'tests/test_blog.py'
    p.write_text(p.read_text().replace('data={"title": "updated", "body": ""}', 'data={"title": "updated", "body": "", "revision": "0", "submission": "edit1"}'))
