from flask_wtf import FlaskForm


class ActionForm(FlaskForm):
    """CSRF only: the section reads its few fields from the form itself."""
