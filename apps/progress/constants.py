from django.utils.translation import gettext_lazy as _

# SRS settings
SRS_LEARNED_THRESHOLD = 21  # The interval in days at which a word is considered learned
SRS_INITIAL_INTERVAL = 1  # Initial recurrence interval (in days)

# Word statuses
WORD_STATUS_PROCESS = "PROCESS"
WORD_STATUS_LEARNED = "LEARNED"

# Messages for user
SRS_WORD_NOT_AVAILABLE_MSG = _("This word is not yet available for review.")
SRS_CORRECT_ANSWER_MSG = _("Correct! The interval has been increased.")
SRS_LEARNED_MSG = _("You have learned the word — {}!")
SRS_WRONG_ANSWER_MSG = _(
    'Incorrect. "{word}" means "{translation}". '
    'Your answer: "{answer}". The word has been reset.'
)
