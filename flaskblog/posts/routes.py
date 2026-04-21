from flask import render_template, url_for, flash, redirect, request, abort
from flaskblog import db
from flaskblog.models import Post, Like, Comment
from flaskblog.posts.forms import PostForm
from flask_login import current_user, login_required
from flaskblog.posts import posts


# ================= CREATE POST =================
@posts.route("/post/new", methods=['GET', 'POST'])
@login_required
def new_post():
    form = PostForm()

    if form.validate_on_submit():

        # ✅ WORD LIMIT (1000)
        if len(form.content.data.split()) > 1000:
            flash("Max 1000 words allowed!", "danger")
            return redirect(url_for('posts.new_post'))

        post = Post(title=form.title.data,
                    content=form.content.data,
                    author=current_user)

        db.session.add(post)
        db.session.commit()

        flash('Your post has been created!', 'success')
        return redirect(url_for('main.home'))

    return render_template('create_post.html', title='New Post', form=form)


# ================= LIKE POST =================
@posts.route("/like/<int:post_id>")
@login_required
def like_post(post_id):
    like = Like.query.filter_by(user_id=current_user.id, post_id=post_id).first()

    if like:
        db.session.delete(like)
    else:
        like = Like(user_id=current_user.id, post_id=post_id)
        db.session.add(like)

    db.session.commit()
    return redirect(url_for('main.home'))


# ================= COMMENT =================
@posts.route("/comment/<int:post_id>", methods=['POST'])
@login_required
def comment(post_id):
    text = request.form.get("comment")

    if not text or len(text.split()) > 250:
        flash("Comment must be under 250 words!", "danger")
        return redirect(url_for('main.home'))

    new_comment = Comment(content=text,
                          user_id=current_user.id,
                          post_id=post_id)

    db.session.add(new_comment)
    db.session.commit()

    return redirect(url_for('main.home'))


# ================= DELETE POST (ADMIN CONTROL) =================
@posts.route("/post/<int:post_id>/delete", methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)

    if post.author != current_user and not current_user.is_admin:
        abort(403)

    db.session.delete(post)
    db.session.commit()

    flash('Post deleted!', 'success')
    return redirect(url_for('main.home'))