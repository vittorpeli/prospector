import csv
import os
import tempfile
from unittest.mock import patch, MagicMock

import gspread

from upload import ler_csv, obter_planilha, escrever_dados


class TestLerCsv:
    def test_ler_csv_com_dados(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv", encoding="utf-8") as f:
            f.write("Nome,Prioridade\nLead1,Alta\nLead2,Média\n")
            path = f.name
        try:
            result = ler_csv(path)
            assert len(result) == 2
            assert result[0]["Nome"] == "Lead1"
            assert result[0]["Prioridade"] == "Alta"
            assert result[1]["Nome"] == "Lead2"
            assert result[1]["Prioridade"] == "Média"
        finally:
            os.unlink(path)

    def test_ler_csv_vazio(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv", encoding="utf-8") as f:
            f.write("Nome,Prioridade\n")
            path = f.name
        try:
            result = ler_csv(path)
            assert result == []
        finally:
            os.unlink(path)

    def test_ler_csv_arquivo_inexistente(self):
        try:
            ler_csv("/nao/existe.csv")
            assert False, "Deveria ter levantado FileNotFoundError"
        except FileNotFoundError:
            pass


class TestObrerPlanilha:
    @patch("upload.gspread.Client")
    def test_abre_planilha_existente(self, MockClient):
        mock_client = MagicMock()
        mock_planilha = MagicMock()
        MockClient.return_value = mock_client
        mock_client.open.return_value = mock_planilha

        result = obter_planilha(mock_client)

        mock_client.open.assert_called_once_with("Leads Prospector")
        mock_planilha.sheet1.clear.assert_called_once()
        assert result == mock_planilha

    @patch("upload.gspread.Client")
    def test_cria_planilha_inexistente(self, MockClient):
        mock_client = MagicMock()
        MockClient.return_value = mock_client
        mock_client.open.side_effect = gspread.SpreadsheetNotFound()
        mock_planilha = MagicMock()
        mock_client.create.return_value = mock_planilha

        result = obter_planilha(mock_client)

        mock_client.open.assert_called_once_with("Leads Prospector")
        mock_client.create.assert_called_once_with("Leads Prospector")
        assert result == mock_planilha


class TestEscreverDados:
    def test_escrever_dados_com_header_bold(self):
        mock_ws = MagicMock()
        leads = [
            {"Nome": "Lead1", "Prioridade": "Alta"},
            {"Nome": "Lead2", "Prioridade": "Média"},
        ]

        escrever_dados(mock_ws, leads)

        mock_ws.update.assert_called_once()
        kwargs = mock_ws.update.call_args.kwargs
        assert kwargs.get("range_name") == "A1"
        assert kwargs.get("values") == [
            ["Nome", "Prioridade"],
            ["Lead1", "Alta"],
            ["Lead2", "Média"],
        ]

        mock_ws.format.assert_any_call("A1:B1", {"textFormat": {"bold": True}})

    def test_escrever_dados_sem_leads(self):
        mock_ws = MagicMock()
        escrever_dados(mock_ws, [])
        mock_ws.resize.assert_called_once_with(rows=1, cols=1)

    def test_escrever_dados_prioridade_alta_verde(self):
        mock_ws = MagicMock()
        leads = [{"Nome": "Lead1", "Prioridade": "Alta"}]

        escrever_dados(mock_ws, leads)

        verde = {"backgroundColor": {"red": 0.8, "green": 0.9, "blue": 0.7}}
        mock_ws.format.assert_any_call("A2:B2", verde)

    def test_escrever_dados_prioridade_media_amarelo(self):
        mock_ws = MagicMock()
        leads = [{"Nome": "Lead1", "Prioridade": "Média"}]

        escrever_dados(mock_ws, leads)

        amarelo = {"backgroundColor": {"red": 1.0, "green": 1.0, "blue": 0.6}}
        mock_ws.format.assert_any_call("A2:B2", amarelo)

    def test_escrever_dados_prioridade_sem_cor(self):
        mock_ws = MagicMock()
        leads = [{"Nome": "Lead1", "Prioridade": "Baixa"}]

        escrever_dados(mock_ws, leads)

        ultimo_call = mock_ws.format.call_args_list[-1]
        chamadas_bold = [c for c in mock_ws.format.call_args_list if c[0][0] == "A1:B1"]
        assert len(chamadas_bold) == 1
        assert len(mock_ws.format.call_args_list) == 1
