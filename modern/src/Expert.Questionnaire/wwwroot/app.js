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
const keys=["title","demo","language","create","question","send","list","refresh","answer","response","empty","success","error"];
let lang="fr", questions=[], statusKey="";
const t=k=>words[lang][keys.indexOf(k)]||words.fr[keys.indexOf(k)];
const status=k=>{statusKey=k;document.querySelector("#status").textContent=k?t(k):"";};
async function request(path,body) {
  const reply=await fetch(path,{method:body===undefined?"GET":"POST",headers:body===undefined?{}:{"Content-Type":"application/json"},body:body===undefined?undefined:JSON.stringify(body)});
  if(!reply.ok) throw Error(String(reply.status));
  return reply.status===204?null:reply.json();
}
function render(){
  const target=document.querySelector("#questions");target.replaceChildren();
  if(!questions.length){const p=document.createElement("p");p.textContent=t("empty");target.append(p);}
  for(const q of questions){
    const article=document.createElement("article"),p=document.createElement("p");p.textContent=q.text;article.append(p);
    if(q.answer!==null){const a=document.createElement("p");a.textContent=t("response")+": "+q.answer;article.append(a);}
    else {
      const form=document.createElement("form"),label=document.createElement("label"),input=document.createElement("textarea"),button=document.createElement("button");
      label.textContent=t("response");input.id="answer-"+q.id;label.htmlFor=input.id;input.required=true;input.maxLength=8000;input.rows=2;button.textContent=t("answer");form.append(label,input,button);
      form.addEventListener("submit",async e=>{e.preventDefault();button.disabled=true;try{await request("/questionnaire/"+encodeURIComponent(q.id)+"/answer",{text:input.value});await refresh();status("success");}catch{status("error");}finally{button.disabled=false;}});
      article.append(form);
    }
    target.append(article);
  }
}
async function refresh(){questions=await request("/questionnaire");render();}
document.querySelector("#lang").addEventListener("change",e=>{lang=words[e.target.value]?e.target.value:"fr";document.documentElement.lang=lang;document.documentElement.dir=lang==="ar"?"rtl":"ltr";document.querySelectorAll("[data-i18n]").forEach(el=>el.textContent=t(el.dataset.i18n));document.title=t("title");status(statusKey);render();});
document.querySelector("#refresh").addEventListener("click",()=>refresh().catch(()=>status("error")));
document.querySelector("#create").addEventListener("submit",async e=>{e.preventDefault();const button=e.target.querySelector("button"),input=document.querySelector("#text");button.disabled=true;try{await request("/questionnaire",{text:input.value});input.value="";await refresh();status("success");}catch{status("error");}finally{button.disabled=false;}});
refresh().catch(()=>status("error"));
