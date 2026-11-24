from flask_wtf import FlaskForm
from wtforms import SubmitField


class SplentFeatureLabGroupsForm(FlaskForm):
    submit = SubmitField("Save splent_feature_lab_groups")
