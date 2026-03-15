import json


def load_word_lists(word_lists_path):
    with open(word_lists_path, "r") as word_lists_file:
        return json.load(word_lists_file)


def score_transcription(transcription, word_lists):
    """
    scoring method:
    - each match from the hostile list counts as 2 (high severity)
    - each match from the less_hostile list counts as 1 (moderate severity)
    - multi-word phrases (e.g. "war crimes") are matched as full phrases
    - bds_percent = total weighted score / total words in text * 100

    word pair detection:
    - if both the hostile and less_hostile lists each have at least one match,
      the text likely contains a coordinated hostile narrative — add a 5 point bonus
    """
    text_lower    = transcription.lower()
    words_total   = len(text_lower.split())
    weighted_score = 0
    hostile_hits      = 0
    less_hostile_hits = 0

    for hostile_word in word_lists["hostile"]:
        count = text_lower.count(hostile_word.lower())
        if count > 0:
            hostile_hits += count
            weighted_score += count * 2

    for less_hostile_word in word_lists["less_hostile"]:
        count = text_lower.count(less_hostile_word.lower())
        if count > 0:
            less_hostile_hits += count
            weighted_score += count

    # --------------------------------------------------------
    # EXTRA: word pair bonus — implied by task
    # reason: instructions say "words that alone aren't problematic
    #         but together signal hostile content"
    # source: implied by task (stage 4 instructions, word pair section)
    # --------------------------------------------------------
    if hostile_hits > 0 and less_hostile_hits > 0:
        weighted_score += 5

    if words_total == 0:
        return 0.0

    return round((weighted_score / words_total) * 100, 2)


def compute_threat_level(bds_percent):
    """
    threshold decisions:
    - none:   below 5% — isolated words, likely coincidental
    - medium: 5% to 20% — noticeable hostile content, worth monitoring
    - high:   above 20% — dominant hostile narrative, requires action
    """
    if bds_percent < 5:
        return "none"
    if bds_percent < 20:
        return "medium"
    return "high"


def build_analysis_result(bds_percent):
    threat_level = compute_threat_level(bds_percent)
    return {
        "bds_percent":      bds_percent,
        "bds_is":           bds_percent >= 5,
        "bds_threat_level": threat_level,
    }
