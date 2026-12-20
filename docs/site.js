const cards = [
  [
    "Casa i vida quotidiana",
    "la cama",
    "el llit",
    "Avui m'he quedat al llit deu minuts més.",
    "Hoy me he quedado en la cama diez minutos más."
  ],
  [
    "Menjar, cuina i mercat",
    "desayunar",
    "esmorzar",
    "Normalment esmorzo un cafè amb llet i una torrada.",
    "Normalmente desayuno un café con leche y una tostada."
  ],
  [
    "Ciutat, botigues i transport",
    "la acera",
    "la vorera",
    "Camina per la vorera que per aquí passen molts cotxes.",
    "Camina por la acera que por aquí pasan muchos coches."
  ],
  [
    "Feina, estudis, diners i tecnologia",
    "el trabajo (empleo / tarea)",
    "la feina",
    "Avui tinc molta feina endarrerida a l'oficina.",
    "Hoy tengo mucho trabajo atrasado en la oficina."
  ],
  [
    "Temps, clima, natura i viatges",
    "pronto / temprano",
    "aviat",
    "Demà m'he de llevar molt aviat per agafar el primer tren.",
    "Mañana me tengo que levantar muy pronto para coger el primer tren."
  ],
  [
    "Cos, salut i roba",
    "la rodilla",
    "el genoll",
    "Em fa mal el genoll dret quan baixo escales.",
    "Me duele la rodilla derecha cuando bajo escaleras."
  ],
  [
    "Gent, família, caràcter i emocions",
    "el abuelo / la abuela",
    "l'avi / l'àvia",
    "Els diumenges anem a dinar a casa dels avis.",
    "Los domingos vamos a comer a casa de los abuelos."
  ],
  [
    "Verbs essencials (vocabulari delta)",
    "hacer",
    "fer",
    "Què fas aquest cap de setmana?",
    "¿Qué haces este fin de semana?"
  ],
  [
    "Connectors, adverbis i quantificadors",
    "mucho / muy (en negativas, interrogativas y condicionales)",
    "gaire",
    "Avui no tinc gaire gana, només menjaré fruita.",
    "Hoy no tengo mucha hambre, solo comeré fruta."
  ],
  [
    "Falsos amics i trampes del castellà",
    "la pierna",
    "la cama",
    "Em fan mal les cames després de pujar tantes escales.",
    "Me duelen las piernas después de subir tantas escaleras."
  ],
  [
    "Català col·loquial, reaccions i modismes",
    "¡que aproveche!",
    "bon profit!",
    "Ja heu començat a dinar? Bon profit a tots!",
    "¿Ya habéis empezado a comer? ¡Que aproveche a todos!"
  ],
  [
    "Verbs conjugats en context (Cloze)",
    "Ayer fui al cine con unos amigos.",
    "Ahir vaig anar al cinema amb uns amics.",
    "",
    ""
  ],
  [
    "Pronoms febles, preposicions i diacrítics (Cloze)",
    "¿Tienes agua fría en la nevera? — Sí, tengo dos botellas.",
    "Tens aigua freda a la nevera? — Sí, en tinc dues ampolles.",
    "",
    ""
  ]
];
const get = id => document.getElementById(id);
const buttons = [...get('topics').children];
let current = 0;
function select(index) {
  current = index;
  const [topic, question] = cards[index];
  get('topic').textContent = topic;
  get('counter').textContent = (index + 1) + ' / ' + cards.length;
  get('question').textContent = question;
  get('ask').hidden = false;
  get('answer').hidden = true;
  get('flip').hidden = false;
  get('flip').setAttribute('aria-expanded', 'false');
  buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(index === i)));
  get('flip').focus({ preventScroll: true });
  document.querySelector('.flash').scrollIntoView({ block: 'nearest' });
}
buttons.forEach((button, i) => button.onclick = () => select(i));
get('flip').onclick = () => {
  const [, , answer, phrase, meaning] = cards[current];
  get('ca').textContent = answer;
  get('phrase').textContent = phrase;
  get('meaning').textContent = meaning;
  get('ask').hidden = true;
  get('answer').hidden = false;
  get('flip').setAttribute('aria-expanded', 'true');
  get('flip').hidden = true;
  get('next').focus();
};
get('next').onclick = () => select((current + 1) % cards.length);
