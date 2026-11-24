from flask import render_template
from splent_io.splent_feature_lab_groups import lab_groups_bp


@lab_groups_bp.route("/lab_groups", methods=["GET"])
def index():
    return render_template("lab_groups/index.html")
