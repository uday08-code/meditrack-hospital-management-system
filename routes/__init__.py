
def register_error_handlers(app):
    from flask import render_template

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template("errors/access_denied.html"), 403

    @app.route("/access-denied")
    def access_denied():
        return render_template("errors/access_denied.html"), 403
