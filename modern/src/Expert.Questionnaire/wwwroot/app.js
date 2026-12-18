"use strict";
const words={
fr:["Questionnaire Expert","Démonstration locale — données non persistantes.","Langue","Poser une question","Question","Envoyer","Questions","Actualiser","Répondre","Réponse","Aucune question.","Opération réussie.","Impossible de terminer l’opération."],
en:["Expert questionnaire","Local demo — data is not persisted.","Language","Ask a question","Question","Submit","Questions","Refresh","Answer","Response","No questions.","Operation successful.","Operation could not be completed."],
es:["Cuestionario experto","Demostración local — los datos no se guardan.","Idioma","Hacer una pregunta","Pregunta","Enviar","Preguntas","Actualizar","Responder","Respuesta","No hay preguntas.","Operación realizada.","No se pudo completar la operación."],
pt:["Questionário Expert","Demonstração local — dados não persistentes.","Idioma","Fazer uma pergunta","Pergunta","Enviar","Perguntas","Atualizar","Responder","Resposta","Nenhuma pergunta.","Operação concluída.","Não foi possível concluir a operação."],
de:["Expert-Fragebogen","Lokale Demo — Daten werden nicht gespeichert.","Sprache","Frage stellen","Frage","Senden","Fragen","Aktualisieren","Antworten","Antwort","Keine Fragen.","Vorgang erfolgreich.","Vorgang konnte nicht abgeschlossen werden."],
it:["Questionario Expert","Demo locale — i dati non sono persistenti.","Lingua","Fai una domanda","Domanda","Invia","Domande","Aggiorna","Rispondi","Risposta","Nessuna domanda.","Operazione riuscita.","Impossibile completare l’operazione."],
ar:["استبيان الخبير","عرض محلي — لا يتم حفظ البيانات.","اللغة","اطرح سؤالاً","السؤال","إرسال","الأسئلة","تحديث","إجابة","الرد","لا توجد أسئلة.","تمت العملية بنجاح.","تعذر إكمال العملية."],
zh:["专家问卷","本地演示 — 数据不会持久保存。","语言","提出问题","问题","提交","问题列表","刷新","回答","答案","没有问题。","操作成功。","无法完成操作。"],
hi:["विशेषज्ञ प्रश्नावली","स्थानीय डेमो — डेटा स्थायी नहीं है।","भाषा","प्रश्न पूछें","प्रश्न","भेजें","प्रश्न","ताज़ा करें","उत्तर दें","उत्तर","कोई प्रश्न नहीं।","कार्य सफल।","कार्य पूरा नहीं हो सका।"],
ja:["Expert 質問票","ローカルデモ — データは永続化されません。","言語","質問する","質問","送信","質問一覧","更新","回答する","回答","質問はありません。","処理が成功しました。","処理を完了できませんでした。"],
ru:["Экспертная анкета","Локальная демонстрация — данные не сохраняются.","Язык","Задать вопрос","Вопрос","Отправить","Вопросы","Обновить","Ответить","Ответ","Нет вопросов.","Операция выполнена.","Не удалось завершить операцию."]
};
const extra={
fr:["Mode local","Utilisateur","Expert humain","Réviseur humain","Question en attente d'une réponse humaine.","Proposition en attente de vérification humaine.","Réponse issue de l’historique vérifié","Source","Examiner la proposition","Valider","Rejeter","Démonstration : ces modes ne sont pas des comptes authentifiés.","Vérifiée le"],
en:["Local mode","User","Human expert","Human reviewer","Question awaiting a human answer.","Candidate awaiting human verification.","Answer from verified history","Source","Review candidate","Approve","Reject","Demo: these modes are not authenticated accounts.","Verified on"],
es:["Modo local","Usuario","Experto humano","Revisor humano","Pregunta pendiente de respuesta humana.","Propuesta pendiente de verificación humana.","Respuesta del historial verificado","Fuente","Revisar propuesta","Validar","Rechazar","Demostración: estos modos no son cuentas autenticadas.","Verificada el"],
pt:["Modo local","Utilizador","Especialista humano","Revisor humano","Pergunta à espera de resposta humana.","Proposta à espera de verificação humana.","Resposta do histórico verificado","Fonte","Rever proposta","Validar","Rejeitar","Demonstração: estes modos não são contas autenticadas.","Verificada em"],
de:["Lokaler Modus","Benutzer","Menschlicher Experte","Menschlicher Prüfer","Frage wartet auf menschliche Antwort.","Vorschlag wartet auf menschliche Prüfung.","Antwort aus geprüftem Verlauf","Quelle","Vorschlag prüfen","Bestätigen","Ablehnen","Demo: Diese Modi sind keine authentifizierten Konten.","Geprüft am"],
it:["Modalità locale","Utente","Esperto umano","Revisore umano","Domanda in attesa di una risposta umana.","Proposta in attesa di verifica umana.","Risposta dallo storico verificato","Fonte","Esamina proposta","Approva","Rifiuta","Demo: queste modalità non sono account autenticati.","Verificata il"],
ar:["الوضع المحلي","المستخدم","خبير بشري","مراجع بشري","السؤال ينتظر إجابة بشرية.","الاقتراح ينتظر التحقق البشري.","إجابة من السجل المتحقق منه","المصدر","مراجعة الاقتراح","اعتماد","رفض","عرض تجريبي: هذه الأوضاع ليست حسابات موثقة.","تم التحقق في"],
zh:["本地模式","用户","人工专家","人工审核员","问题等待人工回答。","候选答案等待人工审核。","来自已验证历史的答案","来源","审核候选答案","批准","拒绝","演示：这些模式不是经过身份验证的账户。","验证时间"],
hi:["स्थानीय मोड","उपयोगकर्ता","मानव विशेषज्ञ","मानव समीक्षक","प्रश्न मानव उत्तर की प्रतीक्षा में है।","प्रस्ताव मानव सत्यापन की प्रतीक्षा में है।","सत्यापित इतिहास से उत्तर","स्रोत","प्रस्ताव की समीक्षा करें","स्वीकृत करें","अस्वीकृत करें","डेमो: ये प्रमाणित खाते नहीं हैं।","सत्यापित तिथि"],
ja:["ローカルモード","ユーザー","人間の専門家","人間のレビュー担当者","人間の回答を待っています。","人間による確認を待っています。","確認済み履歴からの回答","出典","回答案を確認","承認","却下","デモ：これらは認証されたアカウントではありません。","確認日時"],
ru:["Локальный режим","Пользователь","Эксперт-человек","Проверяющий","Вопрос ожидает ответа человека.","Ответ ожидает проверки человеком.","Ответ из проверенной истории","Источник","Проверить предложение","Подтвердить","Отклонить","Демо: это не аутентифицированные аккаунты.","Проверено"]
};
for(const language of Object.keys(words)) words[language].push(...extra[language]);
const keys=["title","demo","language","create","question","send","list","refresh","answer","response","empty","success","error","mode","askMode","humanMode","reviewMode","pendingHuman","pendingReview","verified","source","inspect","approve","reject","reviewWarning","asOf"];
let lang="fr", mode="ask", questions=[], statusKey="", lastResult=null;
const t=k=>words[lang][keys.indexOf(k)]||words.fr[keys.indexOf(k)];
const status=k=>{statusKey=k;document.querySelector("#status").textContent=k?t(k):"";};
async function request(path,body) {
  const reply=await fetch(path,{method:body===undefined?"GET":"POST",headers:body===undefined?{}:{"Content-Type":"application/json"},body:body===undefined?undefined:JSON.stringify(body)});
  if(!reply.ok) throw Error(String(reply.status));
  return reply.status===204?null:reply.json();
}
function textElement(tag,value){const el=document.createElement(tag);el.textContent=value;return el;}
function textButton(key,action){const button=textElement("button",t(key));button.type="button";button.addEventListener("click",action);return button;}
function renderResult(){
  const target=document.querySelector("#result");target.replaceChildren();
  if(!lastResult)return;
  if(lastResult.outcome==="verified_history"&&lastResult.answer&&lastResult.verifiedAt){
    target.append(textElement("h3",t("verified")),textElement("p",lastResult.answer),
      textElement("p",t("source")+": "+lastResult.questionId),
      textElement("p",t("asOf")+": "+new Intl.DateTimeFormat(lang,{dateStyle:"medium",timeStyle:"short"}).format(new Date(lastResult.verifiedAt))));
  } else {
    target.append(textElement("p",t(lastResult.outcome==="pending_verification"?"pendingReview":"pendingHuman")));
  }
}
function render(){
  renderResult();
  const target=document.querySelector("#questions");target.replaceChildren();
  document.querySelector("#ask-panel").hidden=mode!=="ask";
  document.querySelector("#queue-panel").hidden=mode==="ask";
  const displayed=questions.filter(q=>mode==="human"?q.state==="pending_human":mode==="review"?q.state==="pending_verification":false);
  if(!displayed.length)target.append(textElement("p",t("empty")));
  for(const q of displayed){
    const article=document.createElement("article");article.append(textElement("p",q.text));
    if(mode==="human"){
      const form=document.createElement("form"),label=textElement("label",t("response")),input=document.createElement("textarea"),button=textElement("button",t("answer"));
      input.id="answer-"+q.id;label.htmlFor=input.id;input.required=true;input.maxLength=8000;input.rows=2;form.append(label,input,button);
      form.addEventListener("submit",async e=>{e.preventDefault();button.disabled=true;try{await request("/questionnaire/"+encodeURIComponent(q.id)+"/answer",{text:input.value});await refresh();status("pendingReview");}catch{status("error");}finally{button.disabled=false;}});
      article.append(form);
    }else{
      const inspect=textButton("inspect",async ()=>{
        inspect.disabled=true;
        try{
          const candidate=await request("/questionnaire/"+encodeURIComponent(q.id)+"/review");
          const detail=textElement("p",candidate.candidate);
          const decide=approve=>async ()=>{approveButton.disabled=true;rejectButton.disabled=true;try{await request("/questionnaire/"+encodeURIComponent(q.id)+"/review",{revision:candidate.revision,approve});await refresh();status("success");}catch{status("error");approveButton.disabled=false;rejectButton.disabled=false;}};
          const approveButton=textButton("approve",decide(true)),rejectButton=textButton("reject",decide(false));
          rejectButton.className="secondary";article.append(detail,approveButton,rejectButton);inspect.remove();
        }catch{status("error");inspect.disabled=false;}
      });article.append(inspect);
    }
    target.append(article);
  }
}
async function refresh(){if(mode!=="ask")questions=await request("/questionnaire");render();}
document.querySelector("#lang").addEventListener("change",e=>{lang=words[e.target.value]?e.target.value:"fr";document.documentElement.lang=lang;document.documentElement.dir=lang==="ar"?"rtl":"ltr";document.querySelectorAll("[data-i18n]").forEach(el=>el.textContent=t(el.dataset.i18n));document.title=t("title");status(statusKey);render();});
document.querySelector("#mode").addEventListener("change",e=>{mode=e.target.value;status("");render();refresh().catch(()=>status("error"));});
document.querySelector("#refresh").addEventListener("click",()=>refresh().catch(()=>status("error")));
document.querySelector("#create").addEventListener("submit",async e=>{e.preventDefault();const button=e.target.querySelector("button"),input=document.querySelector("#text");button.disabled=true;status("");try{lastResult=await request("/questionnaire",{text:input.value});input.value="";renderResult();}catch{lastResult=null;renderResult();status("error");}finally{button.disabled=false;}});
render();
