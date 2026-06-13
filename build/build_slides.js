const pptx = require("pptxgenjs");
const A = "/Users/alce/projeto-integrador-4b/assets";
const p = new pptx();
p.layout = "LAYOUT_WIDE";          // 13.33 x 7.5 in
p.author = "PI-4B"; p.title = "Plataforma de Inteligência Operacional — Infomach";

const NAVY="0B2545", BLUE="13558C", TEAL="1B9AAA", AMBER="F2A104", RED="D7263D";
const INK="1E293B", MUTE="64748B", LIGHT="F1F5FB", WHITE="FFFFFF", ICE="CADCFC";
const HEAD="Georgia", BODY="Calibri";
const W=13.33, H=7.5, MX=0.7;
const shadow=()=>({type:"outer",color:"000000",blur:8,offset:3,angle:135,opacity:0.12});

function title(s, t, color=NAVY){
  s.addText(t,{x:MX,y:0.45,w:W-2*MX,h:0.85,fontFace:HEAD,fontSize:30,bold:true,color,align:"left",valign:"middle",margin:0});
}
function footer(s,n,dark=false){
  s.addText([{text:"Projeto Integrador IV-B · Infomach",options:{color:dark?"7C90AE":MUTE}}],
    {x:MX,y:H-0.45,w:8,h:0.3,fontFace:BODY,fontSize:9,align:"left",margin:0});
  s.addText(`${n}`,{x:W-1.1,y:H-0.45,w:0.5,h:0.3,fontFace:BODY,fontSize:9,color:dark?"7C90AE":MUTE,align:"right",margin:0});
}
function card(s,x,y,w,h,fill=LIGHT){ s.addShape(p.shapes.ROUNDED_RECTANGLE,{x,y,w,h,fill:{color:fill},line:{type:"none"},rectRadius:0.08,shadow:shadow()}); }
function stat(s,x,y,w,num,label,col=TEAL,h=1.7){
  card(s,x,y,w,h,WHITE);
  s.addText(num,{x:x+0.1,y:y+0.18,w:w-0.2,h:h*0.5,fontFace:HEAD,fontSize:30,bold:true,color:col,align:"center",valign:"middle",margin:0});
  s.addText(label,{x:x+0.12,y:y+h*0.62,w:w-0.24,h:h*0.32,fontFace:BODY,fontSize:12,color:MUTE,align:"center",valign:"top",margin:0});
}
function bullets(s,items,x,y,w,h,sz=16,color=INK){
  s.addText(items.map((t,i)=>({text:t,options:{bullet:{code:"2022",indent:18},breakLine:true,paraSpaceAfter:10,color,fontSize:sz}})),
    {x,y,w,h,fontFace:BODY,valign:"top",margin:0});
}
function imgFit(s,path,ratio,x,y,maxW,maxH){
  let w=maxW, h=w/ratio; if(h>maxH){h=maxH;w=h*ratio;}
  s.addImage({path,x:x+(maxW-w)/2,y:y+(maxH-h)/2,w,h}); return {w,h};
}

/* ===================== 1 · CAPA ===================== */
let s=p.addSlide(); s.background={color:NAVY};
s.addShape(p.shapes.OVAL,{x:10.4,y:-1.6,w:5,h:5,fill:{color:BLUE,transparency:55},line:{type:"none"}});
s.addShape(p.shapes.OVAL,{x:11.8,y:4.6,w:3.6,h:3.6,fill:{color:TEAL,transparency:60},line:{type:"none"}});
s.addText("PROJETO INTEGRADOR IV-B   ·   PUC GOIÁS · CEAD",{x:MX,y:1.0,w:11,h:0.4,fontFace:BODY,fontSize:13,color:TEAL,charSpacing:2,bold:true,margin:0});
s.addText("Plataforma de Inteligência Operacional",{x:MX,y:1.7,w:11.4,h:1.5,fontFace:HEAD,fontSize:44,bold:true,color:WHITE,margin:0});
s.addText("Descoberta de temas recorrentes em um provedor de serviços gerenciados de segurança (MSSP)",
  {x:MX,y:3.25,w:10.6,h:0.9,fontFace:BODY,fontSize:18,color:ICE,margin:0});
s.addShape(p.shapes.RECTANGLE,{x:MX,y:4.5,w:2.2,h:0.05,fill:{color:AMBER},line:{type:"none"}});
s.addText([{text:"Empresa parceira: ",options:{color:"9FB3D1"}},{text:"Infomach",options:{color:WHITE,bold:true}}],
  {x:MX,y:4.7,w:10,h:0.45,fontFace:BODY,fontSize:16,margin:0});
s.addText("Alcebiades Alves Barbosa Filho   ·   Big Data e Inteligência Artificial   ·   Goiânia, 2026",
  {x:MX,y:6.5,w:12,h:0.4,fontFace:BODY,fontSize:13,color:"9FB3D1",margin:0});
s.addNotes("Boa tarde. Vou apresentar o Projeto Integrador IV-B, em parceria com a Infomach, um provedor de serviços gerenciados de segurança. O objetivo foi transformar dois anos de chamados reais em inteligência acionável — validada na nuvem.");

/* ===================== 2 · CONTEXTO ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"A operação da Infomach");
bullets(s,[
 "MSSP em Goiânia/GO: serviços gerenciados de TI e Segurança",
 "Equipes de Rede, Backup, Endpoint, Cloud, SOC, Monitoramento e LGPD",
 "Stack: Firewall/SD-WAN, McAfee, SonicWALL, Veeam, RapidRecovery",
 "Opera na AWS — a PoC rodou no próprio ecossistema do parceiro",
 "Cedeu a base operacional real (anonimizada) — vínculo extensionista",
],MX,1.7,7.1,4.8,16);
stat(s,8.4,1.8,2.2,"~2.000","chamados / mês",TEAL);
stat(s,10.8,1.8,2.0,"334","clientes",BLUE);
stat(s,8.4,3.7,4.4,"52.582 h","de trabalho técnico em ~24 meses",AMBER,1.7);
footer(s,2);
s.addNotes("A Infomach atende centenas de clientes a partir de Goiânia. A própria estrutura de equipes e ferramentas aparece nos dados. Ponto-chave: o parceiro cedeu sua base real, anonimizada, o que dá sustentação acadêmica e extensionista.");

/* ===================== 3 · PROBLEMA ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"O problema, sob a ótica de dados");
bullets(s,[
 "Triagem e roteamento de ~2.000 chamados/mês são manuais",
 "Dependem do conhecimento tácito dos agentes",
 "Sem visão sistemática dos temas que dominam a operação",
 "Automação e dimensionamento decididos “no escuro”",
],MX,1.8,7.4,3.8,17);
card(s,8.7,1.9,3.9,2.0,NAVY);
s.addText("~26 mil h",{x:8.8,y:2.05,w:3.7,h:0.9,fontFace:HEAD,fontSize:40,bold:true,color:AMBER,align:"center",margin:0});
s.addText("de trabalho técnico por ano sem priorização baseada em dados",{x:8.95,y:3.0,w:3.4,h:0.8,fontFace:BODY,fontSize:13,color:ICE,align:"center",margin:0});
s.addText("“Tudo está registrado — mas disperso em 21.259 assuntos de texto livre.”",
  {x:8.7,y:4.2,w:3.9,h:1.0,fontFace:BODY,fontSize:13,italic:true,color:MUTE,align:"center",valign:"top",margin:0});
footer(s,3);
s.addNotes("O coração do problema: a triagem é manual e mora na cabeça dos técnicos. Sem enxergar quais temas se repetem, a empresa decide onde automatizar no escuro — sobre uma operação de cerca de 26 mil horas por ano.");

/* ===================== 4 · BASE DE DADOS ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"A base de dados cedida");
const sc=[["95.291","apontamentos de tempo",TEAL],["42.895","chamados únicos",BLUE],
          ["334","organizações-cliente",NAVY],["53","agentes",TEAL],["21.259","assuntos (texto livre)",AMBER]];
let x4=MX; const w4=(W-2*MX-4*0.25)/5;
sc.forEach(c=>{stat(s,x4,1.9,w4,c[0],c[1],c[2],1.9); x4+=w4+0.25;});
card(s,MX,4.3,W-2*MX,1.7,LIGHT);
s.addText([{text:"Janela jun/2020 – jun/2022   ·   ",options:{bold:true,color:INK}},
  {text:"Governança: ",options:{bold:true,color:NAVY}},
  {text:"17→16 equipes após normalização, e PII vazando no campo de texto (risco LGPD) tratado por mascaramento na camada silver.",options:{color:INK}}],
  {x:MX+0.3,y:4.55,w:W-2*MX-0.6,h:1.2,fontFace:BODY,fontSize:15,valign:"middle",margin:0});
footer(s,4);
s.addNotes("Mais de 95 mil apontamentos cobrindo 24 meses, quase 43 mil chamados, 334 clientes. O grande ativo para IA é o campo de assunto, com mais de 21 mil textos distintos. Já no diagnóstico encontrei equipes duplicadas e dados pessoais no texto, tratados por LGPD.");

/* ===================== 5 · SOLUÇÃO (fluxo) ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"A solução: uma Plataforma de Inteligência Operacional");
const steps=[["Texto dos\nchamados",BLUE],["NLP / Topic\nModeling (LDA)",TEAL],["Temas por volume,\nesforço e equipe",NAVY],["Ação: automação,\nautoatendimento,\notimização",AMBER]];
let bx=MX, bw=2.75, by=2.5, bh=2.0, gap=(W-2*MX-4*bw)/3;
steps.forEach((st0,i)=>{
  card(s,bx,by,bw,bh,WHITE);
  s.addShape(p.shapes.RECTANGLE,{x:bx,y:by,w:bw,h:0.12,fill:{color:st0[1]},line:{type:"none"}});
  s.addText(st0[0],{x:bx+0.1,y:by+0.2,w:bw-0.2,h:bh-0.3,fontFace:BODY,fontSize:16,bold:true,color:INK,align:"center",valign:"middle",margin:0});
  if(i<3) s.addText("➔",{x:bx+bw+gap/2-0.25,y:by+bh/2-0.35,w:0.5,h:0.7,fontFace:BODY,fontSize:30,color:MUTE,align:"center",valign:"middle",margin:0});
  bx+=bw+gap;
});
s.addText("De texto livre disperso para decisões mensuráveis — sem catálogo prévio.",
  {x:MX,y:5.1,w:W-2*MX,h:0.5,fontFace:BODY,fontSize:15,italic:true,color:MUTE,align:"center",margin:0});
footer(s,5);
s.addNotes("A solução é uma plataforma de inteligência operacional cujo motor é a descoberta automática de temas a partir do texto. O modelo agrupa os chamados e nós classificamos cada grupo por volume, horas e equipe — apontando objetivamente onde automatizar, criar autoatendimento ou prevenir.");

/* ===================== 6 · ARQUITETURA ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"Arquitetura Big Data na AWS");
imgFit(s,`${A}/04_arquitetura.png`,1.875,MX,1.45,W-2*MX,5.2);
footer(s,6);
s.addNotes("É um lakehouse serverless na AWS, escolhido porque a Infomach já opera nesse ecossistema. Dados entram no S3, passam pela arquitetura medallion processada por Spark no EMR Serverless e chegam ao gold, consultável por Athena e visualizado no QuickSight. Privacidade tratada por design.");

/* ===================== 7 · PoC NA AWS ===================== */
s=p.addSlide(); s.background={color:NAVY}; title(s,"A PoC rodou de verdade na AWS",WHITE);
const MINT="5EEAD4";
const ev=[["SUCCESS","status do job EMR",MINT],["104 s","tempo de execução",WHITE],["< US$ 0,10","custo total",AMBER],["98%","cobertura (LDA k=12)",MINT]];
let x7=MX; const w7=(W-2*MX-3*0.3)/4;
ev.forEach(c=>{
  card(s,x7,1.8,w7,1.8,"1B3A63");
  s.addText(c[0],{x:x7+0.05,y:1.95,w:w7-0.1,h:0.9,fontFace:HEAD,fontSize:27,bold:true,color:c[2],align:"center",valign:"middle",margin:0});
  s.addText(c[1],{x:x7+0.08,y:2.95,w:w7-0.16,h:0.5,fontFace:BODY,fontSize:12,color:"C7D6EC",align:"center",margin:0});
  x7+=w7+0.3;
});
bullets(s,[
 "AWS EMR Serverless · Apache Spark 3.5 (emr-7.5.0)",
 "O mesmo código PySpark rodou local e no cluster, sem alteração",
 "Recursos (S3, IAM, aplicação EMR) destruídos após a coleta — custo remanescente zero",
],MX,4.1,W-2*MX,2.2,16,ICE);
footer(s,7,true);
s.addNotes("Não foi só teoria: rodou na nuvem. O job concluiu com sucesso em 104 segundos, treinando um LDA de 12 temas sobre 42 mil chamados. O mesmo código rodou local e no cluster, provando escalabilidade. Custo abaixo de dez centavos de dólar, e tudo destruído depois.");

/* ===================== 8 · EVIDÊNCIAS REAIS NA AWS ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"Evidências reais — a PoC rodou na AWS");
{
  const APR="/Users/alce/projeto-integrador-4b/assets/aws_prints";
  const ev2=[
    [`${APR}/01_s3_bucket.jpg`,2.05,"S3 — estrutura do data lake (input · output · logs · scripts)"],
    [`${APR}/02_s3_gold.jpg`,2.05,"S3 — camada gold: resultados gravados pelo Spark"],
    [`${APR}/03_s3_logs.jpg`,2.05,"EMR Serverless — logs do job (SPARK_DRIVER / EXECUTOR)"],
    [`${APR}/04_terminal_success.png`,1.94,"CLI + stdout do Spark — state: SUCCESS · pipeline concluído"],
  ];
  const gx=[0.55,6.95], gy=[1.35,4.18], cw=5.85, chh=2.35;
  ev2.forEach((e,i)=>{
    const x=gx[i%2], y=gy[Math.floor(i/2)];
    card(s,x,y,cw,chh,"F1F5FB");
    imgFit(s,e[0],e[1],x+0.08,y+0.08,cw-0.16,chh-0.16);
    s.addText(e[2],{x:x,y:y+chh+0.02,w:cw,h:0.3,fontFace:BODY,fontSize:10.5,italic:true,color:MUTE,align:"center",margin:0});
  });
}
footer(s,8);
s.addNotes("Aqui está a prova de que não foi só teoria. O bucket S3 com a estrutura do data lake; a camada gold com os resultados gravados pelo Spark; os logs do job no EMR Serverless; e a saída do job com status SUCCESS e o pipeline concluído. Tudo foi destruído após a coleta, com custo remanescente zero.");

/* ===================== 9 · RESULTADOS (temas) ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"12 temas explicam 98% da operação");
imgFit(s,`${A}/01_mapa_oportunidades.png`,1.6,MX,1.5,8.0,5.2);
let iy=1.7;[["6.626","maior volume: alertas antivírus/backup",TEAL],
 ["14.825 h","maior esforço: atividades Cloud/AWS",AMBER],
 ["219 h","maior ciclo: configuração Firewall/EPO",RED]].forEach(c=>{
  card(s,8.95,iy,3.7,1.5,LIGHT);
  s.addText(c[0],{x:9.1,y:iy+0.12,w:3.4,h:0.6,fontFace:HEAD,fontSize:23,bold:true,color:c[2],margin:0});
  s.addText(c[1],{x:9.1,y:iy+0.78,w:3.45,h:0.6,fontFace:BODY,fontSize:12.5,color:MUTE,margin:0});
  iy+=1.7;
});
footer(s,9);
s.addNotes("O modelo identificou 12 temas que cobrem 98% dos chamados. Os maiores em volume são alertas, repetitivos e de baixo esforço. O maior consumidor de horas são atividades gerenciadas em Cloud, com quase 15 mil horas. Cada tema recebe uma classe de ação.");

/* ===================== 10 · AUTOMAÇÃO ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"38% dos chamados são automatizáveis");
imgFit(s,`${A}/06_automacao_donut.png`,1.071,MX-0.1,1.5,5.3,5.3);
bullets(s,[
 "Temas 4 + 6 + 9 (alertas repetitivos) = 16.237 chamados",
 "Equivalem a 38% de todo o volume da operação",
 "Concentram 6.823 horas em alertas de 23–29 min cada",
 "Candidatos diretos a auto-resolução / resposta automática",
 "Liberam os agentes para o trabalho de maior valor",
],6.4,1.9,6.3,4.6,16);
footer(s,10);
s.addNotes("Este é o achado central. Três temas de alertas repetitivos somam mais de 16 mil chamados — 38% da operação — consumindo quase 6.800 horas em tarefas curtas e padronizadas. São candidatos diretos a auto-resolução, liberando a equipe para o que exige cérebro humano.");

/* ===================== 11 · BUSINESS CASE ===================== */
s=p.addSlide(); s.background={color:WHITE}; title(s,"Business case");
card(s,MX,1.8,5.7,3.6,LIGHT);
s.addText("CUSTO",{x:MX+0.3,y:2.0,w:5,h:0.4,fontFace:BODY,fontSize:14,bold:true,color:MUTE,charSpacing:2,margin:0});
bullets(s,["PoC na AWS: < US$ 0,10 (comprovado)","Produção estimada: ~R$ 1,1–2,7 mil/mês","≈ R$ 13–32 mil/ano"],MX+0.3,2.5,5.1,2.6,15);
card(s,6.9,1.8,5.7,3.6,WHITE); s.addShape(p.shapes.RECTANGLE,{x:6.9,y:1.8,w:0.12,h:3.6,fill:{color:TEAL},line:{type:"none"}});
s.addText("BENEFÍCIO",{x:7.25,y:2.0,w:5,h:0.4,fontFace:BODY,fontSize:14,bold:true,color:TEAL,charSpacing:2,margin:0});
s.addText("≈ R$ 192 mil/ano",{x:7.25,y:2.45,w:5.2,h:0.7,fontFace:HEAD,fontSize:30,bold:true,color:NAVY,margin:0});
bullets(s,["~3.200 h/ano (automação + triagem assistida)","Faixa R$ 160–270 mil/ano (a R$ 60/h)","Payback em poucas semanas"],7.25,3.25,5.1,2.0,14);
s.addText([{text:"Riscos mitigados:  ",options:{bold:true,color:NAVY}},
 {text:"PII/LGPD (mascaramento) · deriva do modelo (re-treino) · adoção (gestão de mudança)",options:{color:INK}}],
 {x:MX,y:5.7,w:W-2*MX,h:0.6,fontFace:BODY,fontSize:13.5,align:"center",valign:"middle",margin:0});
footer(s,11);
s.addNotes("Com premissas conservadoras e explícitas, a plataforma economiza cerca de 3.200 horas por ano, ou aproximadamente 192 mil reais. O custo de produção fica em poucos milhares de reais por mês, então o payback acontece em semanas. Os principais riscos têm mitigação prevista.");

/* ===================== 12 · CONCLUSÃO ===================== */
s=p.addSlide(); s.background={color:NAVY};
s.addShape(p.shapes.OVAL,{x:-1.4,y:5.0,w:4.2,h:4.2,fill:{color:BLUE,transparency:60},line:{type:"none"}});
title(s,"Conclusão e extensão",WHITE);
bullets(s,[
 "Da triagem manual “no escuro” a decisões guiadas por dados",
 "Validado de ponta a ponta na AWS, com custo e evidências comprovados",
 "38% dos chamados mapeados como automatizáveis — valor imediato",
 "Extensão: cessão da base real pela Infomach (Termo de Cessão)",
 "Arquitetura pronta para produção e escalável ao crescimento",
],MX,1.8,11.6,3.6,17,ICE);
s.addShape(p.shapes.RECTANGLE,{x:MX,y:5.7,w:2.2,h:0.05,fill:{color:AMBER},line:{type:"none"}});
s.addText("Dados reais  ·  PoC na AWS  ·  R$ 192 mil/ano  ·  Obrigado!",
  {x:MX,y:5.9,w:12,h:0.6,fontFace:HEAD,fontSize:20,bold:true,color:WHITE,margin:0});
s.addNotes("Concluindo: saímos de uma triagem manual baseada em conhecimento tácito para um modelo de decisão guiado por dados, validado na nuvem. Mostramos que 38% dos chamados podem ser automatizados. O caráter extensionista vem da parceria concreta com a Infomach. Obrigado!");

p.writeFile({fileName:"/Users/alce/projeto-integrador-4b/deliverables/Apresentacao_PI4B_Infomach.pptx"})
 .then(f=>console.log("[ok] gerado:",f));
