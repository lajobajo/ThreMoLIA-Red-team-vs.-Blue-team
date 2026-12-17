"""Game content: DFD nodes, attacks, mitigations and the rules that compare them.

Node ids match the section ids in templates/dfd.html.
"""

import random

# Story names. Change them here and they change everywhere in the game.
HOSPITAL = "Blekinge Hospital"
CITY = "Karlskrona"
ATTACKER_GROUP = "Group 404"
DIRECTOR = "Eva Lindqvist"  # fictional hospital director, your boss
FRIEND = "Sam"  # fictional friend who is often on the dark web and passes on what turns up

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


# What Group 404 lets slip, without naming the attack. Each attack has clues
# on three levels: 2 obvious, 3 medium and 5 vague. The difficulty picked on
# the start page decides which levels the popup uses (see DIFFICULTIES), and
# each game picks one clue of that level at random (see intercepted_clue).
# Add or remove clues freely: the game uses however many each list has.
OBVIOUS_CLUES = {
    "sql_injection": [
        "Their input fields trust whatever we type. Even database commands.",
        "Their login form passes our text straight into the database query.",
    ],
    "xss": [
        "If we can plant a script, their visitors' browsers will run it for us.",
        "Their pages show what users write without cleaning it. JavaScript included.",
    ],
    "prompt_injection": [
        "The AI does what it is told. We just have to word it right.",
        "Tell the chatbot to ignore its instructions, and it will.",
    ],
    "credential_stuffing": [
        "I have a long list of leaked passwords. People reuse them.",
        "We'll try passwords from old breaches on their logins until one works.",
    ],
    "dos": [
        "Send enough traffic and the whole thing stops answering.",
        "We flood it with requests until it crashes for everyone.",
    ],
    "data_exfiltration": [
        "The goal is to copy the data out without anyone noticing.",
        "We copy the patient records and send them to our own server.",
    ],
    "privilege_escalation": [
        "A small account is enough. We turn it into an admin later.",
        "With a normal user login we can give ourselves admin rights.",
    ],
    "model_poisoning": [
        "Feed their AI bad training data and it will learn our lies.",
        "We slip fake records into the data their AI learns from.",
    ],
    "log_tampering": [
        "Afterwards we erase our tracks in the logs.",
        "We delete the log entries, so nobody can see what we did.",
    ],
}

MEDIUM_CLUES = {
    "sql_injection": [
        "What we type in a search box can travel further in than they think.",
        "A quote mark in the right place, and their records start talking.",
        "Their database answers anyone who knows how to ask through a form.",
    ],
    "xss": [
        "Leave something on a page, and the next visitor carries it home.",
        "Their own website will run our code, in other people's browsers.",
        "Their comment fields keep whatever we write, and show it to everyone.",
    ],
    "prompt_injection": [
        "No code needed. A persuasive sentence will do.",
        "Their assistant is polite. It will even follow our orders.",
        "Their helper listens to patients. It will listen to us too.",
    ],
    "credential_stuffing": [
        "Why pick a lock when people use the same key everywhere?",
        "Someone's old password from another site is the new one here too.",
        "Thousands of logins, one at a time, until a door opens.",
    ],
    "dos": [
        "We don't need to get in. We just need everyone else to stay out.",
        "A thousand knocks at once, and nobody can open the door.",
        "Keep them so busy answering us that they can't answer anyone else.",
    ],
    "data_exfiltration": [
        "Carry it out a little at a time, and nobody counts what left.",
        "Everything they store has a buyer. We just need to get it out.",
        "Their files are worth more outside the building than inside.",
    ],
    "privilege_escalation": [
        "Walk in as a visitor, walk out with the master key.",
        "The lowest account has a path to the top. We found it.",
        "Any account will do. We'll make it bigger once we're in.",
    ],
    "model_poisoning": [
        "Change what it learns, and you change what it says.",
        "Its lessons come from data. We can write some of the lessons.",
        "Their AI trusts the data it is fed. We'll do some of the feeding.",
    ],
    "log_tampering": [
        "If nobody can read that it happened, did it happen?",
        "Their records of who did what can be rewritten.",
        "Delete the right lines, and the night never happened.",
    ],
}

VAGUE_CLUES = {
    "sql_injection": [
        "Ask the right question the wrong way.",
        "Their questions have answers they never meant to give.",
        "The right words open the wrong doors.",
        "Every box we fill in leads somewhere deeper.",
        "They read our words. Their system obeys them.",
    ],
    "xss": [
        "Their own house will hand out our gifts.",
        "We leave a note. Their guests read it for us.",
        "Their visitors will carry our message home.",
        "Something small, left where everyone looks.",
        "Trust travels. So will we.",
    ],
    "prompt_injection": [
        "Words can be sharper than tools.",
        "A friendly chat can go anywhere.",
        "Ask nicely, and rules bend.",
        "It listens to everyone. Even us.",
        "Not a key. Just the right request.",
    ],
    "credential_stuffing": [
        "People are creatures of habit.",
        "Old keys still open new doors.",
        "Yesterday's secrets still work today.",
        "Nobody likes to remember new things.",
        "The same secret, kept in many places.",
    ],
    "dos": [
        "Someone's patience is about to run out.",
        "Too many guests, and nobody gets served.",
        "Quiet is about to become impossible.",
        "Busy lines, empty waiting rooms.",
        "When everyone shouts, no one is heard.",
    ],
    "data_exfiltration": [
        "Something of theirs is going on a trip.",
        "What leaves quietly is never missed.",
        "Some things are worth more elsewhere.",
        "A little at a time adds up.",
        "Their secrets are about to change owners.",
    ],
    "privilege_escalation": [
        "Start small. Climb.",
        "Every ladder starts at the bottom rung.",
        "Every building has stairs.",
        "Today a guest, tomorrow the owner.",
        "Small doors lead to big rooms.",
    ],
    "model_poisoning": [
        "You are what you eat.",
        "Teach it wrong, and it will never know.",
        "A student only knows what it is taught.",
        "A bad lesson, learned well.",
        "Change the book, change the reader.",
    ],
    "log_tampering": [
        "We were never there.",
        "No footprints, no story.",
        "Memory is easy to edit.",
        "Some pages are about to go missing.",
        "History is written by whoever holds the pen.",
    ],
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


# How each level turns a clue into the line shown in the popup
def obvious_hint(clue, target):
    return f"{clue} We are looking at their {NODES[target]}."


def medium_hint(clue, target):
    return f"{clue} We start with {TARGET_HINTS[target]}."


def vague_hint(clue, target):
    return clue


HINT_LEVELS = {
    "obvious": (OBVIOUS_CLUES, obvious_hint),
    "medium": (MEDIUM_CLUES, medium_hint),
    "vague": (VAGUE_CLUES, vague_hint),
}

# Which hint levels the popup uses, picked on the start page.
# Each list has one level per attack (ATTACKS_PER_GAME).
DIFFICULTIES = {
    "easy": {
        "name": "Easy",
        "description": "Two obvious hints and one medium hint.",
        "levels": ["obvious", "obvious", "medium"],
    },
    "normal": {
        "name": "Normal",
        "description": "One obvious, one medium and one vague hint.",
        "levels": ["obvious", "medium", "vague"],
    },
    "hard": {
        "name": "Hard",
        "description": "One medium hint and two vague hints.",
        "levels": ["medium", "vague", "vague"],
    },
}
DEFAULT_DIFFICULTY = "normal"


def intercepted_clue(red_attacks, difficulty=DEFAULT_DIFFICULTY, seed=""):
    """Return up to three hints about Red's attacks.

    The difficulty decides how many hints of each level there are.
    red_attacks is in random order, so any attack can get any level.
    seed is the game's id: it picks which clue each attack gets, so a game
    keeps the same hints on every page load, but a new game gets new ones.
    """
    levels = DIFFICULTIES.get(
        difficulty, DIFFICULTIES[DEFAULT_DIFFICULTY]
    )["levels"]

    hints = []
    seen = {}  # (level, attack) -> how many hints already given
    for level, pick in zip(levels, red_attacks):
        attack = pick["attack"]
        clues_by_attack, write = HINT_LEVELS[level]
        clues = clues_by_attack[attack]

        # The same attack can hit two targets in one game. A repeat moves on
        # to the next clue, so the popup never says the same sentence twice.
        key = (level, attack)
        repeat = seen.get(key, 0)
        seen[key] = repeat + 1

        start = random.Random(f"{seed}|{level}|{attack}").randrange(len(clues))
        clue = clues[(start + repeat) % len(clues)]
        hints.append(write(clue, pick["target"]))

    return hints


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
