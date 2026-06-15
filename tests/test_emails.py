from unittest.mock import patch, MagicMock

from emails import validate_email_format, build_prompt, call_gemini


class TestValidateEmailFormat:
    def test_empty_email(self):
        assert validate_email_format("") is False

    def test_whitespace_only(self):
        assert validate_email_format("   \n  \n  ") is False

    def test_subject_only_no_body(self):
        email = "Uma dúvida sobre sua empresa, Teste."
        assert validate_email_format(email) is False

    def test_no_subject_line(self):
        email = "\n\nCorpo do email aqui."
        assert validate_email_format(email) is False

    def test_subject_and_one_paragraph(self):
        email = "Uma dúvida sobre sua empresa, Teste.\n\nCorpo do email aqui."
        assert validate_email_format(email) is True

    def test_subject_and_two_paragraphs(self):
        email = (
            "Uma dúvida sobre sua empresa, Teste.\n\n"
            "Primeiro parágrafo.\n\n"
            "Segundo parágrafo."
        )
        assert validate_email_format(email) is True

    def test_subject_and_three_paragraphs(self):
        email = (
            "Uma dúvida sobre sua empresa, Teste.\n\n"
            "P1.\n\n"
            "P2.\n\n"
            "P3."
        )
        assert validate_email_format(email) is True

    def test_subject_and_four_paragraphs(self):
        email = (
            "Uma dúvida sobre sua empresa, Teste.\n\n"
            "P1.\n\n"
            "P2.\n\n"
            "P3.\n\n"
            "P4."
        )
        assert validate_email_format(email) is False

    def test_subject_with_blank_line_then_body(self):
        email = "Uma dúvida sobre sua empresa, Teste.\n\n\n\nParágrafo único."
        assert validate_email_format(email) is True


class TestBuildPrompt:
    def test_build_prompt_contains_nome(self):
        prompt = build_prompt("Empresa X", "A")
        assert "Empresa X" in prompt

    def test_build_prompt_variant_a_proof(self):
        prompt = build_prompt("Teste", "A")
        assert "imobiliária" in prompt
        assert "3x mais contatos" in prompt

    def test_build_prompt_variant_b_proof(self):
        prompt = build_prompt("Teste", "B")
        assert "corretora" in prompt
        assert "organicamente" in prompt

    def test_build_prompt_variant_c_proof(self):
        prompt = build_prompt("Teste", "C")
        assert "negócio local" in prompt
        assert "dobrou" in prompt

    def test_build_prompt_default_to_a(self):
        prompt = build_prompt("Teste", "X")
        assert "imobiliária" in prompt


class TestCallGemini:
    @patch("emails.genai")
    def test_call_gemini_returns_text(self, mock_genai):
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Email gerado"
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model

        result = call_gemini("meu prompt")

        assert result == "Email gerado"
        mock_genai.configure.assert_called_once()
        mock_genai.GenerativeModel.assert_called_once_with("gemini-1.5-flash")
        mock_model.generate_content.assert_called_once_with("meu prompt")
