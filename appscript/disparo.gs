function onOpen() {
  var ui = SpreadsheetApp.getUi();
  ui.createMenu("\u{1F680} Prospec\u00E7\u00E3o")
    .addItem("\u{1F4E8} Enviar emails pendentes", "enviarEmailsPendentes")
    .addToUi();
}

function getEmailData(row, headers) {
  var mensagemIdx = headers.indexOf("Mensagem");
  var emailIdx = headers.indexOf("Email");
  var statusIdx = headers.indexOf("Status");
  var nomeIdx = headers.indexOf("Nome");
  return {
    mensagem: row[mensagemIdx],
    email: row[emailIdx],
    status: row[statusIdx],
    nome: row[nomeIdx],
    mensagemIdx: mensagemIdx,
    statusIdx: statusIdx,
  };
}

function parseMensagem(mensagem) {
  var lines = mensagem.split("\n");
  var assunto = lines[0].replace(/^Subject:\s*/i, "").trim();
  var corpo = lines.slice(1).join("\n").trim();
  return { assunto: assunto, corpo: corpo };
}

function enviarEmailsPendentes() {
  var sheet = SpreadsheetApp.getActiveSheet();
  var data = sheet.getDataRange().getValues();
  var headers = data[0];
  var rows = data.slice(1);

  var enviados = 0;
  var falhas = 0;

  for (var i = 0; i < rows.length; i++) {
    var row = rows[i];
    var info = getEmailData(row, headers);

    if (!info.mensagem || !info.email) continue;

    if (info.status.indexOf("Mensagem gerada") !== 0) continue;

    var parsed = parseMensagem(info.mensagem);
    if (!parsed.assunto || !parsed.corpo) {
      sheet.getRange(i + 2, info.statusIdx + 1).setValue("Erro: assunto ou corpo vazio");
      falhas++;
      continue;
    }

    try {
      GmailApp.sendEmail(info.email, parsed.assunto, parsed.corpo);
      sheet.getRange(i + 2, info.statusIdx + 1).setValue("Enviado");
      enviados++;
    } catch (e) {
      sheet.getRange(i + 2, info.statusIdx + 1).setValue("Erro: " + e.message);
      falhas++;
    }

    Utilities.sleep(2000);
  }

  SpreadsheetApp.getUi().alert(
    "Pronto! " + enviados + " email(s) enviado(s) e " + falhas + " falha(s)."
  );
}
