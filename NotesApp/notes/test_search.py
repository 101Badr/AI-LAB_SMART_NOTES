from unittest.mock import patch

from django.test import TestCase, override_settings
from google.genai import types

from .ai import AIError
from .models import Note
from .search import ask_all_notes, search_notes


def reply(part):
    return types.GenerateContentResponse(candidates=[types.Candidate(
        content=types.Content(role="model", parts=[part]))])


def call(query="olive", name="search_notes"):
    return reply(types.Part.from_function_call(name=name, args={"query": query}))


@override_settings(AI_PRACTICE_MODE=False)
class SearchTests(TestCase):
    def setUp(self):
        self.note = Note.objects.create(title="Olive", body="Oil", tags="garden")

    def test_ranking(self):
        for i in range(6):
            Note.objects.create(title=str(i), body="."*600+"olive")
        rows = search_notes("  OLIVE ")
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["id"], self.note.pk)
        self.assertIn("olive", rows[1]["excerpt"])
        self.assertEqual(search_notes("Garden")[0]["title"], "Olive")
        self.assertFalse(search_notes(" "))

    @patch("notes.search.generate_response")
    def test_grounded(self, model):
        model.side_effect = [call(), reply(types.Part(text='{"answer":"Oil","ids":[1]}'))]
        response = self.client.post("/search/", {"question": "olive"})
        self.assertContains(response, 'href="/1/"')
        self.assertContains(response, "Oil")
        self.assertEqual(model.call_args.args[0][-1].parts[0].function_response.name, "search_notes")

    @patch("notes.search.generate_response")
    def test_function_response_uses_gemini_user_role(self, model):
        first = call()
        first.function_calls[0].id = "search-1"
        final = reply(types.Part(text='{"answer":"Oil","ids":[1]}'))
        model.side_effect = [first, final]

        ask_all_notes("olive")

        history = model.call_args.args[0]
        self.assertEqual([turn.role for turn in history], ["user", "model", "user"])
        result = history[-1].parts[0].function_response
        self.assertEqual(result.id, "search-1")
        self.assertEqual(result.response["notes"][0]["id"], self.note.pk)

    @patch("notes.search.generate_response")
    def test_fake_source(self, model):
        model.side_effect = [call(), reply(types.Part(text='{"answer":"Oil","ids":[99]}'))]
        with self.assertRaises(AIError):
            ask_all_notes("olive")

    @patch("notes.search.generate_response")
    def test_invalid(self, model):
        for bad in [call(" "), call(2), call(name="delete")]:
            model.return_value = bad
            with self.assertRaises(AIError):
                ask_all_notes("olive")
        self.assertEqual(model.call_count, 3)

    @patch("notes.search.generate_response")
    def test_limit(self, model):
        model.return_value = call()
        with self.assertRaises(AIError):
            ask_all_notes("olive")
        self.assertEqual(model.call_count, 4)

    @patch("notes.search.generate_response", side_effect=AIError("Unavailable"))
    def test_errors(self, model):
        self.assertEqual(self.client.put("/search/").status_code, 405)
        self.assertContains(self.client.post("/search/", {"question": " "}), "500")
        model.assert_not_called()
        self.assertContains(self.client.post("/search/", {"question": "hi"}), "Unavailable")

    @override_settings(AI_PRACTICE_MODE=True)
    @patch("notes.ai.genai.Client")
    def test_practice(self, client):
        self.assertFalse(ask_all_notes("unknown")["sources"])
        self.assertEqual(ask_all_notes("olive")["sources"][0]["id"], self.note.pk)
        client.assert_not_called()
