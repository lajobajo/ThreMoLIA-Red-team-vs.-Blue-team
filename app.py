from flask import (
    Flask, render_template, redirect, url_for, session, request, flash
)

import game_data

app = Flask(__name__)

app.secret_key = "dev-secret-key"


@app.context_processor
def story_names():
    # Makes the story names available in every template
    return {
        "hospital": game_data.HOSPITAL,
        "city": game_data.CITY,
        "attacker_group": game_data.ATTACKER_GROUP,
        "director": game_data.DIRECTOR,
    }

@app.route("/")
def home():
    if not session.get("game_started"):
        return render_template("start.html")

    # Session from an older version of the game: start over
    if "blue_mitigations" not in session or "red_attacks" not in session:
        session.clear()
        return render_template("start.html")

    # Story intro shown once, before Blue's first turn
    if session.get("phase") == "intro":
        return render_template("intro.html")

    if session.get("phase") == "result":
        return render_template(
            "result.html",
            round_number=session["round"],
            result=game_data.resolve(
                session["red_attacks"],
                session["blue_mitigations"],
                session.get("blue_threats", [])
            ),
            budget=session["blue_budget"]
        )

    if (
        session["current_team"] == "blue"
        and session.get("blue_step") == "mitigation"
    ):
        return render_template(
            "mitigation.html",
            round_number=session["round"],
            blue_threats=session.get("blue_threats", []),
            blue_budget=session["blue_budget"],
            blue_mitigations=session["blue_mitigations"],
            blue_mitigations_locked=session["blue_mitigations_locked"],
            mitigations=game_data.MITIGATIONS,
            nodes=game_data.NODES,
            attacks=game_data.ATTACKS
        )

    return render_template(
        "turn.html",
        team=session["current_team"],
        round_number=session["round"],
        blue_threats=session.get("blue_threats", []),
        blue_threat_model_locked=session.get(
            "blue_threat_model_locked",
            False
        ),
        attacks=game_data.ATTACKS,
        attacks_by_target=game_data.ATTACKS_BY_TARGET,
        nodes=game_data.NODES,
        max_threats=game_data.MAX_THREATS,
        intercept=game_data.intercepted_clue(session["red_attacks"])
    )


@app.route("/start", methods=["POST"])
def start():
    session["game_started"] = True
    session["current_team"] = "blue"
    session["round"] = 1
    session["phase"] = "intro"
    session["blue_step"] = "threat_model"

# Blue Team state
    session["blue_budget"] = 10
    session["blue_threats"] = []
    session["blue_threat_model_locked"] = False
    session["blue_mitigations"] = []
    session["blue_mitigations_locked"] = False
# Red Team state (the computer picks now, so a clue can leak during Blue's turn)
    session["red_attacks"] = game_data.random_red_attacks()


    return redirect(url_for("home"))

@app.route("/dfd")
def dfd():
    if not session.get("game_started"):
        return redirect(url_for("home"))

    return render_template(
        "dfd.html",
        team=session["current_team"],
        round_number=session["round"],
        game_nodes=game_data.NODES,
        # Blue picks threats in the DFD pop-ups until the threat model is locked
        picking_threats=(
            session.get("current_team") == "blue"
            and session.get("blue_step") == "threat_model"
            and not session.get("blue_threat_model_locked")
        ),
        attacks=game_data.ATTACKS,
        attacks_by_target=game_data.ATTACKS_BY_TARGET,
        blue_threats=session.get("blue_threats", []),
        max_threats=game_data.MAX_THREATS,
        intercept=game_data.intercepted_clue(session["red_attacks"]),
    )

@app.route("/blue-threat-model", methods=["POST"])
def blue_threat_model():
    if not session.get("game_started"):
        return redirect(url_for("home"))

    if (
        session.get("current_team") != "blue"
        or session.get("blue_threat_model_locked")
    ):
        return redirect(url_for("home"))

    threats = []
    for value in request.form.getlist("threat"):
        attack, _, target = value.partition("|")
        threats.append({"attack": attack, "target": target})

    error = game_data.validate_blue_threats(threats)

    if error:
        flash(error)
        return redirect(url_for("home"))

    session["blue_threats"] = threats
    session["blue_threat_model_locked"] = True

    return redirect(url_for("home"))

@app.route("/blue-mitigations", methods=["POST"])
def blue_mitigations():
    if not session.get("game_started"):
        return redirect(url_for("home"))

    if (
        session.get("current_team") != "blue"
        or session.get("blue_step") != "mitigation"
        or session.get("blue_mitigations_locked")
    ):
        return redirect(url_for("home"))

    picks = []
    for value in request.form.getlist("pick"):
        mitigation, _, node = value.partition("|")
        picks.append({"mitigation": mitigation, "node": node})

    error = game_data.validate_blue_mitigations(
        picks,
        session["blue_budget"]
    )

    if error:
        flash(error)
        return redirect(url_for("home"))

    session["blue_mitigations"] = picks
    session["blue_mitigations_locked"] = True

    return redirect(url_for("home"))

@app.route("/end-turn", methods=["POST"])
def end_turn():
    if not session.get("game_started"):
        return redirect(url_for("home"))

    if session.get("blue_step") == "mitigation":
        # Blue must lock mitigations before the game is decided
        if not session.get("blue_mitigations_locked"):
            return redirect(url_for("home"))

        session["phase"] = "result"

    else:
        # Blue must lock the threat model before ending the turn
        if not session.get("blue_threat_model_locked"):
            return redirect(url_for("home"))

        session["blue_step"] = "mitigation"

    return redirect(url_for("home"))


@app.route("/begin", methods=["POST"])
def begin():
    if not session.get("game_started"):
        return redirect(url_for("home"))

    # Leave the intro and start Blue's first turn
    session["phase"] = "turn"

    return redirect(url_for("home"))


@app.route("/reset")
def reset():
    session.clear()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
