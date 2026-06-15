from unittest.mock import patch, MagicMock
import requests

from enrich import extract_emails_from_html, scrape_website_for_emails


class TestExtractEmailsFromHtml:
    def test_extract_simple_email(self):
        html = "<html><body>Contato: contato@example.com</body></html>"
        assert extract_emails_from_html(html) == ["contato@example.com"]

    def test_extract_multiple_emails(self):
        html = "<body>a@a.com.br e b@b.com</body>"
        result = extract_emails_from_html(html)
        assert set(result) == {"a@a.com.br", "b@b.com"}

    def test_extract_mailto_link(self):
        html = '<a href="mailto:sac@empresa.com.br">Fale conosco</a>'
        assert extract_emails_from_html(html) == ["sac@empresa.com.br"]

    def test_filter_noreply(self):
        html = "<body>noreply@example.com e contato@example.com</body>"
        assert extract_emails_from_html(html) == ["contato@example.com"]

    def test_filter_wordpress(self):
        html = "<body>wordpress@example.com</body>"
        assert extract_emails_from_html(html) == []

    def test_filter_google_domain(self):
        html = '<a href="mailto:contato@gmail.com">Email</a>'
        assert extract_emails_from_html(html) == []

    def test_deduplicate_emails(self):
        html = "<body>a@a.com a@a.com A@a.com</body>"
        assert extract_emails_from_html(html) == ["a@a.com"]

    def test_no_email_returns_empty(self):
        html = "<html><p>Sem email aqui</p></html>"
        assert extract_emails_from_html(html) == []

    def test_empty_html(self):
        assert extract_emails_from_html("") == []


class TestScrapeWebsiteForEmails:
    @patch("enrich.requests.Session")
    def test_successful_scrape(self, mock_session_class):
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        mock_resp = MagicMock()
        mock_resp.text = "Email: contato@teste.com.br"
        mock_session.get.return_value = mock_resp

        result = scrape_website_for_emails("www.teste.com.br", mock_session)
        assert result == ["contato@teste.com.br"]
        mock_session.get.assert_called_once()

    @patch("enrich.requests.Session")
    def test_request_error_returns_empty(self, mock_session_class):
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        mock_session.get.side_effect = requests.ConnectionError("Connection error")

        result = scrape_website_for_emails("www.teste.com.br", mock_session)
        assert result == []

    def test_empty_url_returns_empty(self):
        session = MagicMock()
        assert scrape_website_for_emails("", session) == []
        assert scrape_website_for_emails(None, session) == []
