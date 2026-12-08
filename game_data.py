"""Game content: DFD nodes, attacks, mitigations and the rules that compare them.

Node ids match the section ids in templates/dfd.html.
"""

import random

# Story names. Change them here and they change everywhere in the game.
HOSPITAL = "Blekinge Hospital"
CITY = "Karlskrona"
ATTACKER_GROUP = "Group 404"
DIRECTOR = "Eva Lindqvist"  # fictional hospital director, your boss

ATTACKS_PER_GAME = 3
BLUE_WINS_IF_BLOCKED_AT_LEAST = 2
MAX_THREATS = 5  # Blue can only pick this many threats, so they have to prioritise

NODES = {
    "doctor": "Doctor (external)",
    "patient": "Patient",
    "web": "Web Frontend",
    "chatbot": "AI Chatbot",
    "backend": "Backend API",
    "bookings": "Bookings Database",
    "analysis": "AI Analysis",
    "staff-doctor": "Doctor (staff)",
    "management": "Management Staff",
}

# Attacks the computer can pick for Red. "targets" are the nodes the attack can be aimed at.
ATTACKS = {
    "sql_injection": {
        "name": "SQL Injection",
        "stride": "Tampering",
        "targets": ["backend", "bookings"],
    },
    "xss": {
        "name": "Cross-Site Scripting (XSS)",
        "stride": "Tampering",
        "targets": ["web"],
    },
    "prompt_injection": {
        "name": "Prompt Injection",
        "stride": "Tampering",
        "targets": ["chatbot"],
    },
    "credential_stuffing": {
        "name": "Credential Stuffing",
        "stride": "Spoofing",
        "targets": ["web", "staff-doctor", "management"],
    },
    "dos": {
        "name": "Denial of Service",
        "stride": "Denial of Service",
        "targets": ["web", "chatbot", "backend"],
    },
    "data_exfiltration": {
        "name": "Data Exfiltration",
        "stride": "Information Disclosure",
        "targets": ["bookings"],
    },
    "privilege_escalation": {
        "name": "Privilege Escalation",
        "stride": "Elevation of Privilege",
        "targets": ["backend", "analysis"],
    },
    "model_poisoning": {
        "name": "Model Poisoning",
        "stride": "Tampering",
        "targets": ["analysis"],
    },
    "log_tampering": {
        "name": "Log Tampering",
        "stride": "Repudiation",
        "targets": ["backend"],
    },
}

# The story told on the result page for each attack.
# "hit" is shown when the attack gets through, "stopped" when it is blocked.
ATTACK_STORIES = {
    "sql_injection": {
        "hit": "A search field turns into a command line. The database answers questions it was never meant to hear.",
        "stopped": "The strange input is treated as plain text. The database shrugs it off.",
    },
    "xss": {
        "hit": "A patient opens the booking page and a hidden script quietly takes over their session.",
        "stopped": "The script shows up as harmless text on the page and never runs.",
    },
    "prompt_injection": {
        "hit": "The chatbot is talked into ignoring its instructions and starts saying things it should keep to itself.",
        "stopped": "The chatbot politely refuses and sticks to its job.",
    },
    "credential_stuffing": {
        "hit": "A password leaked from another site still works here. Someone is now logged in under another name.",
        "stopped": "Thousands of leaked passwords are tried. None of them gets anyone in.",
    },
    "dos": {
        "hit": "The system drowns in fake traffic. Patients who need an appointment get an error page.",
        "stopped": "The flood is filtered out. Patients never notice that anything happened.",
    },
    "data_exfiltration": {
        "hit": "Patient records leave the building, one quiet transfer at a time.",
        "stopped": "The attackers reach for the records and come away with nothing they can use.",
    },
    "privilege_escalation": {
        "hit": "An ordinary account quietly becomes an administrator.",
        "stopped": "The account asks for more rights than it has, and the answer is no.",
    },
    "model_poisoning": {
        "hit": "Bad examples slip into the training data. The AI analysis starts giving advice that looks right and is wrong.",
        "stopped": "The tampered data is spotted and thrown out before the AI learns from it.",
    },
    "log_tampering": {
        "hit": "Lines disappear from the logs. Nobody can prove what happened, or who did it.",
        "stopped": "The logs cannot be rewritten. Every step the intruder took is still there.",
    },
}

# The ending, from best to worst. {hospital}, {director} and {group} are filled in.
ENDINGS = {
    "all_blocked": {
        "message": "Not one of them got through. I don't know what you did, but keep doing it.",
        "story": "{group} gives up and goes looking for an easier target.",
    },
    "blue_wins": {
        "message": "We took a hit, but we are still standing. Let's close that gap before they come back.",
        "story": "Most of the attack fails. {hospital} opens its doors as usual the next morning.",
    },
    "red_wins": {
        "message": "You stopped some of it, but not enough. Meet me at seven. We have patients to inform.",
        "story": "{group} got further into {hospital} than anyone can afford.",
    },
    "nothing_blocked": {
        "message": "Everything got through. Call in the whole team, now.",
        "story": "{group} walks straight through {hospital}'s systems.",
    },
}

# Node id -> attack ids that can be aimed at it, in NODES order. Nodes no
# attack can target are left out.
ATTACKS_BY_TARGET = {
    node: [id for id, attack in ATTACKS.items() if node in attack["targets"]]
    for node in NODES
    if any(node in attack["targets"] for attack in ATTACKS.values())
}

# Mitigations Blue can buy. "blocks" are attack ids the mitigation stops and
# "targets" are the nodes it can be placed on. The more attacks a mitigation
# blocks, the more it costs.
MITIGATIONS = {
    "input_validation": {
        "name": "Input Validation / Parameterized Queries",
        "cost": 4,
        "blocks": ["sql_injection", "xss", "prompt_injection"],
        "targets": ["backend", "bookings", "web", "chatbot"],
    },
    "rate_limiting": {
        "name": "Rate Limiting / WAF",
        "cost": 3,
        "blocks": ["dos", "credential_stuffing"],
        "targets": ["web", "chatbot", "backend"],
    },
    "rbac": {
        "name": "RBAC / Least Privilege",
        "cost": 3,
        "blocks": ["privilege_escalation", "data_exfiltration"],
        "targets": ["backend", "bookings", "analysis"],
    },
    "mfa": {
        "name": "Multi-Factor Authentication",
        "cost": 2,
        "blocks": ["credential_stuffing"],
        "targets": ["web", "staff-doctor", "management"],
    },
    "encryption_at_rest": {
        "name": "Encryption at Rest",
        "cost": 2,
        "blocks": ["data_exfiltration"],
        "targets": ["bookings"]
    },
    "prompt_guardrails": {
        "name": "Prompt Guardrails",
        "cost": 2,
        "blocks": ["prompt_injection"],
        "targets": ["chatbot"],
    },
    "training_data_integrity": {
        "name": "Training Data Integrity Checks",
        "cost": 2,
        "blocks": ["model_poisoning"],
        "targets": ["analysis"]
    },
    "audit_logging": {
        "name": "Tamper-Proof Audit Logging",
        "cost": 1,
        "blocks": ["log_tampering"],
        "targets": ["backend"],
    },
}


def random_red_attacks():
    """Pick the computer's attacks: random attacks, each on a valid target.

    The same attack is never picked twice on the same target.
    """
    options = []
    for id, attack in ATTACKS.items():
        for target in attack["targets"]:
            options.append({"attack": id, "target": target})

    return random.sample(options, ATTACKS_PER_GAME)


# What Group 404 lets slip, without naming the attack. The popup shows one
# obvious, one medium and one vague hint: one for each of Red's attacks.
OBVIOUS_CLUES = {
    "sql_injection": "Their input fields trust whatever we type. Even database commands.",
    "xss": "If we can plant a script, their visitors' browsers will run it for us.",
    "prompt_injection": "The AI does what it is told. We just have to word it right.",
    "credential_stuffing": "I have a long list of leaked passwords. People reuse them.",
    "dos": "Send enough traffic and the whole thing stops answering.",
    "data_exfiltration": "The goal is to copy the data out without anyone noticing.",
    "privilege_escalation": "A small account is enough. We turn it into an admin later.",
    "model_poisoning": "Feed their AI bad training data and it will learn our lies.",
    "log_tampering": "Afterwards we erase our tracks in the logs.",
}

MEDIUM_CLUES = {
    "sql_injection": "What we type in a search box can travel further in than they think.",
    "xss": "Leave something on a page, and the next visitor carries it home.",
    "prompt_injection": "No code needed. A persuasive sentence will do.",
    "credential_stuffing": "Why pick a lock when people use the same key everywhere?",
    "dos": "We don't need to get in. We just need everyone else to stay out.",
    "data_exfiltration": "Carry it out a little at a time, and nobody counts what left.",
    "privilege_escalation": "Walk in as a visitor, walk out with the master key.",
    "model_poisoning": "Change what it learns, and you change what it says.",
    "log_tampering": "If nobody can read that it happened, did it happen?",
}

VAGUE_CLUES = {
    "sql_injection": "Ask the right question the wrong way.",
    "xss": "Their own house will hand out our gifts.",
    "prompt_injection": "Words can be sharper than tools.",
    "credential_stuffing": "People are creatures of habit.",
    "dos": "Someone's patience is about to run out.",
    "data_exfiltration": "Something of theirs is going on a trip.",
    "privilege_escalation": "Start small. Climb.",
    "model_poisoning": "You are what you eat.",
    "log_tampering": "We were never there.",
}

# Roundabout names for the targets, used by the medium hint
TARGET_HINTS = {
    "web": "the page every patient sees first",
    "chatbot": "the one that talks back to patients",
    "backend": "the engine room behind the website",
    "bookings": "the place where every appointment is written down",
    "analysis": "the machine that studies their data",
    "staff-doctor": "the people in white coats on the inside",
    "management": "the people who run the place from their offices",
}


def intercepted_clue(red_attacks):
    """Return up to three hints about Red's attacks, from obvious to vague.

    red_attacks is in random order, so any attack can get any level.
    """
    levels = [
        lambda a, t: f"{OBVIOUS_CLUES[a]} We are looking at their {NODES[t]}.",
        lambda a, t: f"{MEDIUM_CLUES[a]} We start with {TARGET_HINTS[t]}.",
        lambda a, t: VAGUE_CLUES[a],
    ]

    return [
        hint(pick["attack"], pick["target"])
        for hint, pick in zip(levels, red_attacks)
    ]


def validate_blue_threats(picks):
    """Return an error message, or None if Blue's threat picks are valid."""
    if not picks:
        return "Pick at least one threat."

    if len(picks) > MAX_THREATS:
        return f"You can pick at most {MAX_THREATS} threats."

    seen = set()
    for pick in picks:
        attack = ATTACKS.get(pick["attack"])
        if attack is None or pick["target"] not in attack["targets"]:
            return "Every threat needs a valid target."

        key = (pick["attack"], pick["target"])
        if key in seen:
            return "You can't pick the same threat on the same target twice."
        seen.add(key)

    return None


def validate_blue_mitigations(picks, budget):
    """Return an error message, or None if Blue's picks are valid."""
    if not picks:
        return "Pick at least one mitigation."

    seen = set()
    total = 0
    for pick in picks:
        mitigation = MITIGATIONS.get(pick["mitigation"])
        if mitigation is None or pick["node"] not in mitigation["targets"]:
            return "Every mitigation needs a valid node."

        key = (pick["mitigation"], pick["node"])
        if key in seen:
            return "You can't place the same mitigation on the same node twice."
        seen.add(key)

        total += mitigation["cost"]

    if total > budget:
        return f"Over budget: {total} / {budget}."

    return None


def resolve(red_attacks, blue_mitigations, blue_threats=None):
    """Compare Red's attacks with Blue's mitigations and decide the winner."""
    blue_threats = blue_threats or []
    identified = {(t["attack"], t["target"]) for t in blue_threats}

    attack_results = []
    mitigation_results = [
        {
            "name": MITIGATIONS[m["mitigation"]]["name"],
            "node": NODES[m["node"]],
            "cost": MITIGATIONS[m["mitigation"]]["cost"],
            "stopped": [],
        }
        for m in blue_mitigations
    ]

    for pick in red_attacks:
        blocked_by = []
        for i, m in enumerate(blue_mitigations):
            mitigation = MITIGATIONS[m["mitigation"]]
            if m["node"] == pick["target"] and pick["attack"] in mitigation["blocks"]:
                blocked_by.append(mitigation["name"])
                mitigation_results[i]["stopped"].append(
                    ATTACKS[pick["attack"]]["name"]
                )

        attack_results.append({
            "name": ATTACKS[pick["attack"]]["name"],
            "stride": ATTACKS[pick["attack"]]["stride"],
            "target": NODES[pick["target"]],
            "blocked": bool(blocked_by),
            "blocked_by": blocked_by,
            "story": ATTACK_STORIES[pick["attack"]][
                "stopped" if blocked_by else "hit"
            ],
            "identified": (pick["attack"], pick["target"]) in identified,
        })

    blocked_count = sum(1 for r in attack_results if r["blocked"])
    identified_count = sum(1 for r in attack_results if r["identified"])

    winner = "blue" if blocked_count >= BLUE_WINS_IF_BLOCKED_AT_LEAST else "red"

    if blocked_count == len(attack_results):
        ending = "all_blocked"
    elif winner == "blue":
        ending = "blue_wins"
    elif blocked_count:
        ending = "red_wins"
    else:
        ending = "nothing_blocked"

    names = {"hospital": HOSPITAL, "director": DIRECTOR, "group": ATTACKER_GROUP}

    return {
        "attacks": attack_results,
        "mitigations": mitigation_results,
        "blocked": blocked_count,
        "succeeded": len(attack_results) - blocked_count,
        "identified": identified_count,
        "winner": winner,
        "ending": {
            key: text.format(**names) for key, text in ENDINGS[ending].items()
        },
    }
