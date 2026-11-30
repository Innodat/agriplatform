"""The immutable published definition projection shared by the protected readers."""
import json

from capture_commands import Closed, Identifier, Revision
from questionnaire import QuestionnaireDefinition, parse_definition


class PublishedQuestionnaire(Closed):
    questionnaire_id: Identifier
    questionnaire_version_id: Identifier
    questionnaire_version: Revision
    definition: QuestionnaireDefinition


def published_questionnaire(row):
    display_version = row['display_version']
    if type(display_version) is not int:
        raise ValueError('invalid_display_version')
    return PublishedQuestionnaire(
        questionnaire_id=str(row['questionnaire_id']),
        questionnaire_version_id=str(row['id']),
        questionnaire_version=str(display_version),
        definition=parse_definition(json.dumps(row['definition'], allow_nan=False, ensure_ascii=False,
                                               separators=(',', ':'))),
    )
