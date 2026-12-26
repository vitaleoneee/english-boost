from django.utils.translation import gettext_lazy as _

# SRS settings
SRS_LEARNED_THRESHOLD = 21  # The interval in days at which a word is considered learned
SRS_INITIAL_INTERVAL = 1  # Initial recurrence interval (in days)

WORD_ACHIEVEMENTS = [
    (5, "beginner"),
    (10, "first-ten"),
    (50, "vocabulary-builder"),
    (100, "vocabulary-master"),
    (1000, "one-thousand-words"),
]

TIME_ACHIEVEMENTS = [
    (1, "first-day"),
    (7, "disciplined-learner"),
    (30, "like-clockwork"),
]

SRS_ACHIEVEMENTS = [
    (1, "first-review"),
    (10, "power-of-repetition"),
    (100, "memory-champion"),
]

FLAWLESS_SRS_ACHIEVEMENTS = [
    (5, "iron-focus"),
    (10, "perfect-session"),
]

# Translated title and description for each achievement code
ACHIEVEMENT_TEXTS = {
    "beginner": (
        _("Beginner"),
        _("Learn 5 words"),
    ),
    "first-ten": (
        _("First Ten"),
        _("Learn 10 words"),
    ),
    "vocabulary-builder": (
        _("Vocabulary Builder"),
        _("Learn 50 words"),
    ),
    "vocabulary-master": (
        _("Vocabulary Master"),
        _("Learn 100 words"),
    ),
    "one-thousand-words": (
        _("One Thousand Words"),
        _("Learn 1000 words"),
    ),
    "first-day": (
        _("First Day"),
        _("Study for one day"),
    ),
    "disciplined-learner": (
        _("Disciplined Learner"),
        _("Study for 7 days in a row"),
    ),
    "like-clockwork": (
        _("Like Clockwork"),
        _("Study for 30 days in a row"),
    ),
    "night-owl": (
        _("Night Owl"),
        _("Study between 00:00 and 05:00"),
    ),
    "first-review": (
        _("First Review"),
        _("Complete your first review"),
    ),
    "power-of-repetition": (
        _("Power of Repetition"),
        _("Complete 10 reviews"),
    ),
    "memory-champion": (
        _("Memory Champion"),
        _("Complete 100 reviews"),
    ),
    "iron-focus": (
        _("Iron Focus"),
        _("Complete 5 reviews without mistakes"),
    ),
    "perfect-session": (
        _("Perfect Session"),
        _("Complete 10 reviews without mistakes"),
    ),
    "the-cleaner": (
        _("The Cleaner"),
        _("Delete 10 words from your study list"),
    ),
}

# Word statuses
WORD_STATUS_PROCESS = "PROCESS"
WORD_STATUS_LEARNED = "LEARNED"

# Messages for user
SRS_WORD_NOT_AVAILABLE_MSG = _("This word is not yet available for review.")
SRS_CORRECT_ANSWER_MSG = _("Correct! The interval has been increased.")
SRS_LEARNED_MSG = _("You have learned the word — {}!")
SRS_WRONG_ANSWER_MSG = _('Incorrect. The word "{}" has been reset.')
