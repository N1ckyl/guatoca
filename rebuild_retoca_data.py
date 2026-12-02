# -*- coding: utf-8 -*-
import json
import os
import re
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_DATA_PATH = os.path.join(BASE_DIR, 'data', 'game_data.json')
LABELS_PATH = os.path.join(BASE_DIR, 'data', 'labels.json')
REVIEW_LIST_PATH = os.path.join(BASE_DIR, 'data', 'new_questions_review.json')

with open(GAME_DATA_PATH, 'r', encoding='utf-8') as f:
    game_data = json.load(f)

with open(LABELS_PATH, 'r', encoding='utf-8') as f:
    labels_data = json.load(f)

# 1. Reemplazar marca "La Guatoca" / "Guatoca" -> "Retoca"
def rebrand_text(s):
    if not isinstance(s, str):
        return s
    s = s.replace('La Guatoca', 'Retoca')
    s = s.replace('la Guatoca', 'Retoca')
    s = s.replace('LA GUATOCA', 'RETOCA')
    s = s.replace('Guatoca', 'Retoca')
    s = s.replace('guatoca', 'retoca')
    s = s.replace('@retoca.es', '@retoca.app')
    return s

for lvl in game_data.get('levels', []):
    if 'title' in lvl:
        lvl['title'] = rebrand_text(lvl['title'])
    if 'description' in lvl:
        lvl['description'] = rebrand_text(lvl['description'])

for k in list(labels_data.get('descriptions', {}).keys()):
    labels_data['descriptions'][k] = rebrand_text(labels_data['descriptions'][k])

# Agregar metadatos de los 7 niveles de intensidad
INTENSITY_LEVELS = [
    {
        "id": "desconocidos",
        "name": "Desconocidos",
        "emoji": "🤝",
        "color": "#38bdf8",
        "badge": "Suave",
        "desc": "Rompehielos divertidos y cero incomodidad para gente que se acaba de conocer."
    },
    {
        "id": "amigos",
        "name": "Amigos",
        "emoji": "🍻",
        "color": "#4ade80",
        "badge": "Fiesta",
        "desc": "Sube la confianza, retos graciosos, chisme ligero y rondas de tragos."
    },
    {
        "id": "mas_que_amigos",
        "name": "Más que amigos",
        "emoji": "😉",
        "color": "#facc15",
        "badge": "Coqueteo",
        "desc": "Tensión divertida, indirectas, miradas cómplices y retos entre chicos y chicas."
    },
    {
        "id": "algo",
        "name": "Algo",
        "emoji": "💘",
        "color": "#fb923c",
        "badge": "Ligue",
        "desc": "Para casi-algos o citas: preguntas de atracción, celos y acercamiento físico."
    },
    {
        "id": "novios",
        "name": "Novios",
        "emoji": "❤️",
        "color": "#ec4899",
        "badge": "Pareja",
        "desc": "Complicidad, secretos de relación, fidelidad, romance y retos sensuales."
    },
    {
        "id": "hot",
        "name": "Hot",
        "emoji": "🔥",
        "color": "#ef4444",
        "badge": "Picante",
        "desc": "Subido de tono +18: besos, prendas fuera y confesiones muy atrevidas."
    },
    {
        "id": "sex",
        "name": "Sex",
        "emoji": "😈",
        "color": "#a855f7",
        "badge": "Extremo",
        "desc": "Nivel máximo +18 sin censura: fantasías explícitas y retos extremos."
    }
]

game_data['intensityLevels'] = INTENSITY_LEVELS

# 2. Clasificar todas las preguntas existentes por nivel de intensidad
SEX_KW = [
    'follar', 'follad', 'folland', 'sexo', 'sexual', 'sexting', 'corrida', 'correrte', 'corriese',
    'orgasmo', 'pene', 'polla', 'verga', 'vagina', 'coño', 'clítoris', 'succionador', 'pezón',
    'pezones', 'masturb', 'paja', 'kamasutra', 'bdsm', 'trío', 'orgía', 'porno', 'partes íntimas',
    'genitales', 'vibrador', 'lubricante', 'condón', 'preservativo', 'anal', 'oral', 'mamar',
    'eyacul', 'fetiche', 'nude', 'pack', 'chupar', 'en la cama', 'acostado', 'acostarte',
    'virgen', 'virginidad', 'erección', 'gime', 'gemir', 'gimiendo', 'lame un pezón'
]

HOT_KW = [
    'striptease', 'prenda', 'ropa interior', 'bragas', 'calzoncillos', 'tanga', 'sujetador',
    'cachond', 'caliente', 'cuarto oscuro', 'desnud', 'con lengua', 'morreo', 'morrear',
    'pechos', 'tetas', 'culo', 'culito', 'nalgas', 'lame', 'lamer', 'muerde', 'erótic',
    'sensual', 'besa el cuello', 'bese el cuello', 'fantasía', 'stripper', 'ponerme a tono'
]

NOVIOS_KW = [
    'pareja', 'novio', 'novia', 'novios', 'relación', 'aniversario', 'fidelidad', 'infiel',
    'cuernos', 'celos', 'celoso', 'celosa', 'casar', 'casarte', 'casarías', 'suegro', 'suegra',
    'convivir', 'compromiso', 'enamorad'
]

ALGO_KW = [
    'ex ', ' ex', 'exnov', 'cita', 'primera cita', 'tinder', 'bumble', 'grindr', 'crush',
    'atrae', 'atracción', 'atractiv', 'besar', 'beso', 'besado', 'besarías', 'bésate', 'pico',
    'ligar', 'ligue', 'liado', 'liarte', 'ghost', 'enamor', 'casi algo'
]

MAS_QUE_AMIGOS_KW = [
    'secreto', 'guapo', 'guapa', 'cuerpo', 'coquete', 'mirada', 'piropo', 'chupito', 'bofetada',
    'abraz', 'whatsapp', 'instagram', 'historia', 'stalke', 'borracho', 'borracha', 'verdad',
    'mejor amigo', 'confiesa', 'vergüenza', 'red flag', 'cringe', 'tóxic'
]

AMIGOS_KW = [
    'fiesta', 'fiestero', 'chupito', 'trago', 'copa', 'vaso', 'alcohol', 'cerveza', 'resaca',
    'baila', 'canta', 'imita', 'flexiones', 'macarena', 'apodo', 'tatuaje', 'piercing', 'dinero',
    'uber', 'discoteca', 'bar', 'llamar', 'audio', 'foto', 'reto'
]

def classify_intensity(text, category, games_str):
    t = text.lower()
    g = (games_str or '').lower()

    if category == 'hot3' or any(k in t for k in SEX_KW):
        return 'sex'
    if category == 'hot2' or any(k in t for k in HOT_KW):
        return 'hot'
    if category == 'hot1':
        if any(k in t for k in SEX_KW):
            return 'sex'
        return 'hot'
    if any(k in t for k in NOVIOS_KW) or ('couple' in g and ('pareja' in t or 'relación' in t)):
        return 'novios'
    if any(k in t for k in ALGO_KW):
        return 'algo'
    if any(k in t for k in MAS_QUE_AMIGOS_KW):
        return 'mas_que_amigos'
    if any(k in t for k in AMIGOS_KW):
        return 'amigos'
    # Categorías de reacción física o trivialidades suaves son geniales para desconocidos
    if category in ['drink', 'event', 'mlt', 'versus', 'flash']:
        return 'desconocidos'
    return 'amigos'

def detect_gender_requirement(text):
    t = text.lower()
    if '{oppositeplayer}' in t or '{otherboy}' in t or '{othergirl}' in t:
        return 'pair_opposite'
    if 'todos los hombres' in t or 'todas las mujeres' in t:
        return 'group_gender'
    if '{otherplayer}' in t:
        return 'pair_any'
    return 'none'

for cat, items in game_data['cards'].items():
    for it in items:
        it['text'] = rebrand_text(it.get('text', ''))
        if not it.get('intensity'):
            it['intensity'] = classify_intensity(it['text'], cat, it.get('games', ''))

# 3. NUEVAS PREGUNTAS INVESTIGADAS Y CURADAS PARA TODOS LOS NIVELES Y MODOS (INCLUYENDO RETOS CHICO <-> CHICA)
NEW_CURATED_CARDS = {
    # ================== 1. DESCONOCIDOS (Rompehielos, Cero Incómodos, Social) ==================
    "desconocidos": [
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, si tuvieras un superpoder completamente inútil, ¿cuál elegirías? Respóndelo o toma 1 trago."},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál es la película que todo el mundo ama pero a ti te parece aburrida?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, si solo pudieras comer un plato por el resto de tu vida, ¿cuál sería?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál fue el primer concierto al que fuiste en tu vida o a cuál sueñas ir?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, si te dieran un millón de dólares para gastar en 24 horas, ¿qué sería lo primero que comprarías?"},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, preséntate con tu mejor voz de locutor de radio frente a todos o toma 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, hazle un cumplido genuino a {oppositePlayer} sobre su estilo o energía hoy."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, choca los cinco con la persona de tu derecha usando la mano izquierda sin mirar o bebe 1 trago."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he saludado con emoción a un desconocido pensando que era un amigo."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he buscado mis gafas o mi teléfono teniéndolos en la mano o puestos."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he practicado frente al espejo qué decir antes de una llamada o reunión importante."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he abierto la nevera tres veces seguidas esperando que apareciera comida nueva mágicamente."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he fingido estar muy ocupado mirando el móvil para no saludar a alguien en la calle."},
        {"cat": "drink", "games": "classic,xxl,flash,hammered,desconocidos", "text": "Toman 1 trago todos los que hayan llegado hoy en transporte público o Uber."},
        {"cat": "drink", "games": "classic,xxl,flash,hammered,desconocidos", "text": "Toman 1 trago las chicas si son mayoría en la mesa; si son minoría, toman los chicos."},
        {"cat": "event", "games": "classic,xxl,flash,desconocidos", "text": "RONDA DE NOMBRES: {turn} debe decir el nombre de todos los presentes en menos de 6 segundos. Si falla o duda, toma 2 tragos."},
        {"cat": "mlt", "games": "mlt,desconocidos", "text": "¿Quién es más probable que se haga amigo de todo el bar antes de que acabe la noche?"},
        {"cat": "mlt", "games": "mlt,desconocidos", "text": "¿Quién es más probable que sobreviva primero en una isla desierta?"},
        {"cat": "versus", "games": "versus,desconocidos", "text": "El equipo que tenga más países visitados sumando entre sus miembros gana. El equipo perdedor toma 1 trago."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Di 3 comidas callejeras en 5 segundos o toma 1 trago."},
    ],

    # ================== 2. AMIGOS (Fiesta, Humor, Tragos, Salseo Moderado) ==================
    "amigos": [
        {"cat": "truth", "games": "classic,xxl,hammered,tod,amigos", "text": "{turn}, ¿cuál fue tu peor excusa para cancelar un plan y quedarte en casa viendo series?"},
        {"cat": "truth", "games": "classic,xxl,hammered,tod,amigos", "text": "{turn}, si tuvieras que revisar el historial de Google de alguien del grupo, ¿a quién se lo mirarías primero?"},
        {"cat": "truth", "games": "classic,xxl,hammered,tod,amigos", "text": "{turn}, ¿cuál es tu placer culposo musical que cantas a todo pulmón cuando nadie te escucha?"},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,amigos", "text": "{turn}, imita la forma de caminar y los gestos de {otherPlayer} hasta que el resto lo adivine o bebe 2 tragos."},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,amigos", "text": "{turn}, habla con acento extranjero (argentino, español o mexicano) durante las próximas 2 rondas o bebe 2 tragos."},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,amigos", "text": "{turn}, manda un audio cantando el coro más dramático de una balada al último chat de WhatsApp que tengas o toma 3 tragos."},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,amigos", "text": "{turn} y {oppositePlayer} se juegan piedra, papel o tijera al mejor de 1: quien pierda se toma 2 tragos."},
        {"cat": "nhie", "games": "classic,xxl,hammered,nhie,amigos", "text": "Yo nunca he dado like sin querer a una foto de hace 3 años mientras stalkeaba a alguien."},
        {"cat": "nhie", "games": "classic,xxl,hammered,nhie,amigos", "text": "Yo nunca me he quedado dormido en el cine o en medio de una fiesta."},
        {"cat": "nhie", "games": "classic,xxl,hammered,nhie,amigos", "text": "Yo nunca he mandado una captura de pantalla hablando mal de alguien a esa misma persona por error."},
        {"cat": "nhie", "games": "classic,xxl,hammered,nhie,amigos", "text": "Yo nunca he fingido entender un tema de conversación solo para no quedar mal en el grupo."},
        {"cat": "drink", "games": "classic,xxl,hammered,amigos", "text": "Toma 2 tragos el que diga 'esta es la última' y siempre termine quedándose hasta el cierre."},
        {"cat": "drink", "games": "classic,xxl,hammered,amigos", "text": "Toma 1 trago el chico con la batería más baja y 1 trago la chica con más notificaciones pendientes."},
        {"cat": "event", "games": "classic,xxl,hammered,amigos", "text": "EL NÚMERO PROHIBIDO: Empiecen a contar desde el 1 en círculo. En los múltiplos de 3 hay que decir 'RETOCA'. Quien falle toma 2 tragos."},
        {"cat": "mlt", "games": "mlt,amigos", "text": "¿Quién es más probable que mande un mensaje a su ex a las 4:00 a.m. arrepintiéndose al día siguiente?"},
        {"cat": "mlt", "games": "mlt,amigos", "text": "¿Quién es más probable que pierda las llaves o el teléfono antes de que acabe la fiesta?"},
        {"cat": "versus", "games": "versus,amigos", "text": "Verdad o Shot exprés: El equipo que confiese más rápido una vergüenza real de fiesta gana. El otro equipo bebe 2 tragos."},
        {"cat": "flash", "games": "flash,amigos", "text": "Di 3 excusas que usaste para llegar tarde este mes. Cada persona que haya usado una igual toma 1 trago."},
    ],

    # ================== 3. MÁS QUE AMIGOS (Tensión Divertida, Coqueteo, Parejas Mixtas) ==================
    "mas_que_amigos": [
        {"cat": "truth", "games": "classic,xxl,hammered,hot,tod,mas_que_amigos", "text": "{turn}, ¿qué es lo primero en lo que te fijas de {oppositePlayer} cuando salen de fiesta?"},
        {"cat": "truth", "games": "classic,xxl,hammered,tod,mas_que_amigos", "text": "{turn}, ¿qué persona de esta sala tiene la sonrisa más atractiva según tú? Responde o toma 2 tragos."},
        {"cat": "truth", "games": "classic,xxl,hammered,tod,mas_que_amigos", "text": "{turn}, ¿alguna vez has coqueteado solo para conseguir tragos gratis o algún favor?"},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,mas_que_amigos", "text": "{turn}, sostén una mirada intensa sin reírte con {oppositePlayer} durante 20 segundos. Quien parpadee o ría primero bebe 2 tragos."},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,mas_que_amigos", "text": "{turn} y {oppositePlayer} intercambian una prenda exterior o accesorio (chaqueta, gorra, gafas o reloj) por las próximas 3 rondas."},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,mas_que_amigos", "text": "{turn}, dile al oído a {oppositePlayer} el piropo más atrevido o gracioso que se te ocurra sin que los demás oigan."},
        {"cat": "dare", "games": "classic,xxl,hammered,tod,mas_que_amigos", "text": "{turn}, dale un abrazo de 10 segundos a {oppositePlayer} mientras le dices por qué es buena compañía o toma 2 tragos."},
        {"cat": "nhie", "games": "classic,xxl,nhie,mas_que_amigos", "text": "Yo nunca he sentido atracción secreta por alguien que decía que era 'solo mi amigo/a'."},
        {"cat": "nhie", "games": "classic,xxl,nhie,mas_que_amigos", "text": "Yo nunca he mandado un mensaje de '¿estás despierto/a?' después de la medianoche buscando salseo."},
        {"cat": "nhie", "games": "classic,xxl,nhie,mas_que_amigos", "text": "Yo nunca he respondido una historia de Instagram solo para iniciar conversación con alguien que me gustaba."},
        {"cat": "drink", "games": "classic,xxl,hammered,mas_que_amigos", "text": "Toman 2 tragos todos los que hayan venido hoy con ganas de ligar con alguien de la fiesta."},
        {"cat": "drink", "games": "classic,xxl,hammered,mas_que_amigos", "text": "{turn} elige a una chica y a un chico del grupo para que brinden juntos y tomen 1 trago mirándose a los ojos."},
        {"cat": "event", "games": "classic,xxl,mas_que_amigos", "text": "MIRADAS CRUZADAS: Durante las próximas 2 rondas, cada vez que {turn} beba, {oppositePlayer} debe brindar y acompañarlo con 1 sorbo."},
        {"cat": "mlt", "games": "mlt,mas_que_amigos", "text": "¿Quién es más probable que dé el primer paso para besar a alguien esta misma noche?"},
        {"cat": "mlt", "games": "mlt,mas_que_amigos", "text": "¿Quién es más probable que esté fingiendo que solo quiere amistad cuando en realidad le gusta alguien presente?"},
        {"cat": "flash", "games": "flash,mas_que_amigos", "text": "Di 3 indirectas típicas que tiras por chat cuando alguien te gusta. Quien las haya recibido toma 1 trago."},
    ],

    # ================== 4. ALGO (Casi Algo, Citas, Tensión Romántica Directa) ==================
    "algo": [
        {"cat": "truth", "games": "classic,xxl,hot,couple,tod,algo", "text": "{turn}, ¿qué fue lo primero que pensaste cuando viste a {oppositePlayer} con ojos de atracción?"},
        {"cat": "truth", "games": "classic,xxl,hot,couple,tod,algo", "text": "{turn}, si tuvieras que elegir obligatoriamente a una persona presente para una cita a solas hoy, ¿a quién elegirías?"},
        {"cat": "truth", "games": "classic,xxl,hot,tod,algo", "text": "{turn}, ¿te has puesto celoso/a alguna vez viendo a tu 'casi algo' hablar con otra persona en una fiesta?"},
        {"cat": "dare", "games": "classic,xxl,hot,couple,tod,algo", "text": "{turn}, dale un beso lento en la mejilla o muy cerca de la comisura a {oppositePlayer}, o toma 3 tragos."},
        {"cat": "dare", "games": "classic,xxl,hot,couple,tod,algo", "text": "{turn}, dale un masaje en los hombros o cuello a {oppositePlayer} durante 30 segundos o bebe 3 tragos."},
        {"cat": "dare", "games": "classic,xxl,hot,couple,tod,algo", "text": "{turn}, coge de la mano a {oppositePlayer} durante los próximos 2 turnos completos sin soltarla, o ambos toman 2 tragos."},
        {"cat": "dare", "games": "classic,xxl,hot,couple,tod,algo", "text": "{turn}, susúrrale al oído a {oppositePlayer} qué es lo que más te gusta de su físico."},
        {"cat": "nhie", "games": "classic,xxl,nhie,hot,algo", "text": "Yo nunca me he quedado atrapado/a en un 'casi algo' durante más de tres meses sabiendo que no iba a ningún lado."},
        {"cat": "nhie", "games": "classic,xxl,nhie,hot,algo", "text": "Yo nunca he fingido que me gustó un beso solo para no hacer sentir mal a la otra persona."},
        {"cat": "nhie", "games": "classic,xxl,nhie,hot,algo", "text": "Yo nunca me he liado con alguien en un coche o cine por la adrenalina del momento."},
        {"cat": "drink", "games": "classic,xxl,hammered,algo", "text": "Toman 2 tragos todos los que tengan ahora mismo un 'casi algo' sin resolver."},
        {"cat": "event", "games": "classic,xxl,algo", "text": "RETO DE QUÍMICA: {turn} y {oppositePlayer} deben apoyar sus frentes juntas durante 15 segundos en silencio. Si se ríen o se apartan antes, toman 2 tragos."},
        {"cat": "mlt", "games": "mlt,algo", "text": "¿Quién es más probable que termine enamorándose primero en un rollo sin compromiso?"},
        {"cat": "versus", "games": "versus,algo", "text": "Parejas mixtas al frente: El equipo que consiga mantener una mirada seductora más tiempo sin reírse gana. El perdedor bebe 2 tragos."},
        {"cat": "flash", "games": "flash,algo", "text": "Confiesa 3 señales claras de que alguien te está tirando la onda en 5 segundos o bebe 2 tragos."},
    ],

    # ================== 5. NOVIOS (Parejas, Intimidad, Complicidad, Celos) ==================
    "novios": [
        {"cat": "truth", "games": "couple,classic,xxl,tod,novios", "text": "{turn}, ¿qué hábito secreto de tu pareja (o de {oppositePlayer}) te vuelve loco/a pero te da pena admitirlo?"},
        {"cat": "truth", "games": "couple,classic,xxl,tod,novios", "text": "{turn}, ¿en qué momento exacto supiste que sentías algo fuerte por tu pareja o por alguien especial?"},
        {"cat": "truth", "games": "couple,classic,xxl,tod,novios", "text": "{turn}, ¿qué parte del cuerpo de {oppositePlayer} te parece más sexy y por qué?"},
        {"cat": "truth", "games": "couple,classic,xxl,tod,novios", "text": "{turn}, ¿alguna vez has revisado a escondidas el móvil o los likes de tu pareja por celos?"},
        {"cat": "dare", "games": "couple,classic,xxl,tod,novios", "text": "{turn}, dale un beso apasionado de 5 segundos en los labios o cuello a {oppositePlayer} (si son pareja o aceptan), o tómense 3 tragos juntos."},
        {"cat": "dare", "games": "couple,classic,xxl,tod,novios", "text": "{turn}, siéntate en las piernas de {oppositePlayer} durante toda esta ronda mientras brindan o toma 3 tragos."},
        {"cat": "dare", "games": "couple,classic,xxl,tod,novios", "text": "{turn}, véndale los ojos a {oppositePlayer} y dale un beso sorpresa en el rostro o cuello para que adivine dónde fue."},
        {"cat": "nhie", "games": "couple,classic,xxl,nhie,novios", "text": "Yo nunca he stalkeado al ex de mi pareja actual a las 2 de la mañana por pura curiosidad."},
        {"cat": "nhie", "games": "couple,classic,xxl,nhie,novios", "text": "Yo nunca he iniciado una discusión por una tontería estando pasado/a de copas."},
        {"cat": "nhie", "games": "couple,classic,xxl,nhie,novios", "text": "Yo nunca he guardado ropa interior especial solo para sorprender en una cita."},
        {"cat": "drink", "games": "couple,classic,xxl,novios", "text": "Las parejas o duplas chico-chica de la mesa eligen quién bebe menos hoy y esa persona toma 2 tragos para igualar."},
        {"cat": "event", "games": "couple,classic,xxl,novios", "text": "CONFESIÓN DE PAREJA: {turn} debe decir 3 cosas que le enamoran o encantan de {oppositePlayer}. Si duda, toma 2 tragos."},
        {"cat": "mlt", "games": "mlt,couple,novios", "text": "¿Quién de los presentes es más probable que sea el/la más celoso/a en una relación?"},
        {"cat": "mlt", "games": "mlt,couple,novios", "text": "¿Quién es más probable que proponga una escapada romántica sorpresa de fin de semana?"},
        {"cat": "flash", "games": "flash,couple,novios", "text": "Di 3 reglas de oro para que una relación sobreviva a una fiesta como la de hoy o toma 2 tragos."},
    ],

    # ================== 6. HOT (+18 Picante, Prendas, Besos, Juegos de Calor) ==================
    "hot": [
        {"cat": "hot1", "games": "hot,classic,xxl,couple,tod", "text": "{turn}, ¿cuál es el mensaje más picante que has enviado o recibido por chat esta semana?"},
        {"cat": "hot1", "games": "hot,classic,xxl,tod", "text": "{turn}, si tuvieras que elegir a {oppositePlayer} u otro jugador para pasar 5 minutos en un cuarto oscuro, ¿qué pasaría?"},
        {"cat": "hot1", "games": "hot,classic,xxl,couple,tod", "text": "{turn}, ¿qué parte del cuerpo de {oppositePlayer} te llama más la atención para besar ahora mismo?"},
        {"cat": "hot2", "games": "hot,couple,dare", "text": "{turn}, deja que {oppositePlayer} te dé un beso suave en el cuello durante 8 segundos sin apartarte o toma 4 tragos."},
        {"cat": "hot2", "games": "hot,couple,dare", "text": "{turn}, haz una pasarela sexy hasta {oppositePlayer} y báilale sensualmente 10 segundos o bebe 3 tragos."},
        {"cat": "hot2", "games": "hot,dare", "text": "{turn}, quítate una prenda de ropa ahora mismo (camisa, suéter, cinturón o calzado) o tómate un shot doble."},
        {"cat": "hot2", "games": "hot,couple,dare", "text": "{turn}, dale de beber un sorbo de tu vaso a {oppositePlayer} sin usar las manos (o acércale el vaso con tus labios) o paguen 3 tragos."},
        {"cat": "truth", "games": "hot,couple,tod", "text": "{turn}, ¿alguna vez has tenido un sueño erótico con alguien que está en esta habitación? Confiesa o bebe 4 tragos."},
        {"cat": "truth", "games": "hot,couple,tod", "text": "{turn}, ¿prefieres tomar el control y dominar o dejarte llevar en un momento íntimo?"},
        {"cat": "nhie", "games": "hot,nhie,couple", "text": "Yo nunca he jugado con un cubo de hielo sobre el cuerpo de alguien para subir la temperatura."},
        {"cat": "nhie", "games": "hot,nhie,couple", "text": "Yo nunca he mandado una foto subida de tono y me he arrepentido un segundo después."},
        {"cat": "nhie", "games": "hot,nhie,couple", "text": "Yo nunca he besado el cuello de alguien en una fiesta hasta dejarle marca."},
        {"cat": "drink", "games": "hot,classic,hammered", "text": "Toman 2 tragos todos los que no lleven ropa interior negra o hayan pensado en alguien de la sala hoy."},
        {"cat": "event", "games": "hot,classic", "text": "SUBE EL CALOR: {turn} y {oppositePlayer} eligen quién da un beso en la clavícula al otro; si ninguno acepta, ambos beben 3 tragos."},
        {"cat": "mlt", "games": "mlt,hot", "text": "¿Quién es más probable que mande por accidente una foto íntima al grupo familiar?"},
        {"cat": "versus", "games": "versus,hot", "text": "Reto Hot por equipos: El equipo que consiga primero que una pareja chico-chica haga un baile sensual de 10 segundos gana. El otro toma 3 tragos."},
    ],

    # ================== 7. SEX (+18 Extremo, Sin Censura, Fantasías y Retos Máximos) ==================
    "sex": [
        {"cat": "hot3", "games": "hot,couple,sex", "text": "{turn}, pasa un cubito de hielo con tus labios desde el cuello hasta el abdomen de {oppositePlayer} (si ambos consienten) o bebe un fondo completo."},
        {"cat": "hot3", "games": "hot,couple,sex", "text": "{turn}, toma un trago en tu boca y pásaselo boca a boca a {oppositePlayer} sin derramar nada o quítense una prenda cada uno."},
        {"cat": "hot3", "games": "hot,couple,sex", "text": "{turn}, susúrrale al oído a {oppositePlayer} con voz muy sensual qué le harías si estuvieran completamente solos en la cama ahora mismo."},
        {"cat": "hot3", "games": "hot,couple,sex", "text": "{turn} y {oppositePlayer} adoptan una postura sugerente elegida por el grupo durante 30 segundos sin reírse, o beben 4 tragos cada uno."},
        {"cat": "truth", "games": "hot,couple,tod,sex", "text": "{turn}, descríbete a ti mismo/a en la cama usando solo tres palabras muy explícitas y directas o toma 4 tragos."},
        {"cat": "truth", "games": "hot,couple,tod,sex", "text": "{turn}, ¿cuál ha sido el lugar más loco, público o arriesgado donde has tenido sexo o fantaseas hacerlo?"},
        {"cat": "truth", "games": "hot,couple,tod,sex", "text": "{turn}, ¿cuál es tu fantasía sexual más intensa o fetiche que aún te falta por cumplir?"},
        {"cat": "truth", "games": "hot,couple,tod,sex", "text": "{turn}, ¿alguna vez has fingido un orgasmo solo para terminar rápido? Cuenta la verdad o toma un shot."},
        {"cat": "nhie", "games": "hot,nhie,couple,sex", "text": "Yo nunca he tenido sexo rápido en un coche o baño público con el miedo de que nos pillaran."},
        {"cat": "nhie", "games": "hot,nhie,couple,sex", "text": "Yo nunca he usado juguetes sexuales (vibradores, esposas, vendas o control remoto) en la cama."},
        {"cat": "nhie", "games": "hot,nhie,couple,sex", "text": "Yo nunca he fantaseado con hacer un trío o experimentar con otra persona estando en pareja."},
        {"cat": "nhie", "games": "hot,nhie,couple,sex", "text": "Yo nunca he grabado un video íntimo casero o hecho sexting explícito desde el trabajo."},
        {"cat": "nhie", "games": "hot,nhie,couple,sex", "text": "Yo nunca he dejado a mi pareja o rollo desesperado/a a propósito solo para alargar el juego previo."},
        {"cat": "mlt", "games": "mlt,hot,sex", "text": "¿Quién es más probable que tenga un cajón secreto lleno de juguetes sexuales y lubricantes?"},
        {"cat": "mlt", "games": "mlt,hot,sex", "text": "¿Quién es más probable que termine teniendo sexo en los baños de una discoteca o en un probador?"},
        {"cat": "drink", "games": "hot,couple,sex", "text": "Beben 3 tragos quienes hayan tenido sexo en las últimas 48 horas; si nadie lo admite, bebe toda la mesa."},
        {"cat": "event", "games": "hot,couple,sex", "text": "MODO SIN CENSURA: {turn} y {oppositePlayer} deben confesar al unísono su postura sexual favorita a la cuenta de 3. Quien dude bebe 3 tragos."},
    ]
}

EXTRA_REINFORCEMENTS = {
    "desconocidos": [
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál ha sido el viaje más épico o raro que has hecho hasta ahora?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿qué talento oculto absurdo tienes que casi nadie conoce?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál fue el peor corte de pelo o moda que usaste en el colegio?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿a qué celebridad o personaje de serie te han dicho que te pareces?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál es la comida rara o mezcla extraña que te encanta y los demás odian?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿qué idioma o habilidad te gustaría aprender de golpe mañana mismo?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál es tu serie o videojuego favorito para maratonear un domingo?"},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, haz tu mejor imitación de un personaje famoso o película durante 15 segundos o toma 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, choca los cinco con {oppositePlayer} y digan una palabra al azar al mismo tiempo; si coinciden brindan, si no, toman 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, aguanta sin reírte 20 segundos mientras {otherPlayer} intenta hacerte reír sin tocarte o toma 2 tragos."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, haz equilibrio en un pie durante 15 segundos con los ojos cerrados o bebe 2 tragos."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, di un trabalenguas rápido elegido por el grupo sin equivocarte o toma 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, dibuja en el aire con tu dedo un animal para que {oppositePlayer} lo adivine en 10 segundos; si falla, ambos toman 1 trago."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca me he equivocado de persona al abrazar por detrás creyendo que era alguien conocido."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he dicho 'igualmente' cuando el camarero o repartidor me dijo 'que disfrutes la comida'."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he tropezado en público y he mirado al suelo como si hubiera habido un escalón invisible."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he cantado una canción en inglés inventándome por completo la letra."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he olvidado el nombre de alguien justo dos segundos después de que me lo dijera."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he entrado a una tienda solo a aprovechar el aire acondicionado y salir sin comprar nada."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Di 3 capitales de Europa en 5 segundos o toma 1 trago."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Nombra 3 marcas de cerveza o gaseosa en 5 segundos o toma 1 trago."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Di 3 películas de Disney en 5 segundos o toma 1 trago."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Todos los que hayan viajado en avión este año toman 1 trago."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Di 3 aplicaciones que usas todos los días. Quien coincida en las 3 toma 1 trago."},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿qué canción pones siempre cuando necesitas subir el ánimo al instante?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿prefieres playa o montaña para unas vacaciones ideales? Si pierdes en votación, tomas 1 trago."},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál fue tu dibujo animado o serie infantil favorita de pequeño/a?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, si pudieras cenar esta noche con cualquier personaje histórico o famoso, ¿con quién sería?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿cuál es el trabajo más curioso o raro que llegaste a pensar tener de niño/a?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿qué comida típica de tu país o ciudad defenderías a muerte?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿qué hobby te gustaría probar este año aunque nunca hayas tenido tiempo?"},
        {"cat": "truth", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, ¿eres más de madrugar o de trasnochar? Quien sea tu opuesto en la mesa toma 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, di tu nombre al revés lo más rápido posible o bebe 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, choca los puños con todos los presentes haciendo un saludo diferente con cada uno o toma 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, tararea una canción muy conocida para que {oppositePlayer} la adivine en 10 segundos; si no, toman 1 trago cada uno."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, sostén un objeto pequeño en equilibrio sobre tu cabeza durante 15 segundos o toma 2 tragos."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, haz una cara graciosa para una foto imaginaria y mantenla 5 segundos o bebe 1 trago."},
        {"cat": "dare", "games": "classic,xxl,flash,tod,desconocidos", "text": "{turn}, di 5 palabras que rimen con tu nombre en 10 segundos o bebe 1 trago."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca me he reído en voz alta por un meme estando en un lugar totalmente silencioso."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he intentado empujar una puerta que decía claramente 'Tirar/Jalar'."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he puesto alarma cinco veces seguidas por la mañana y aun así llegué tarde."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he fingido que entendí un chiste solo porque todos alrededor se estaban riendo."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca me he quedado sin batería justo cuando necesitaba pedir transporte o mostrar un código."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he saludado a la cámara en una videollamada olvidando que la mía estaba apagada."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca he comprado algo online de madrugada y me sorprendí cuando llegó días después."},
        {"cat": "nhie", "games": "classic,xxl,flash,nhie,desconocidos", "text": "Yo nunca me he dormido escuchando un pódcast o audiolibro intentando descansar 5 minutos."},
        {"cat": "event", "games": "classic,xxl,flash,desconocidos", "text": "RIMA RÁPIDA: {turn} dice una palabra cualquiera y en orden todos dicen una rima. El primero que repita o se trabe en 4 segundos toma 1 trago."},
        {"cat": "event", "games": "classic,xxl,flash,desconocidos", "text": "CATEGORÍA EXPRESS: {turn} elige 'Marcas de autos', 'Frutas' o 'Series'. El primero que repita o dude más de 3 segundos bebe 1 trago."},
        {"cat": "drink", "games": "classic,xxl,flash,hammered,desconocidos", "text": "Brindan y toman 1 trago todos los que cumplan años entre julio y diciembre."},
        {"cat": "drink", "games": "classic,xxl,flash,hammered,desconocidos", "text": "Toma 1 trago quien lleve zapatillas blancas puestas hoy."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Di 3 sabores de helado favoritos en 5 segundos o toma 1 trago."},
        {"cat": "flash", "games": "flash,desconocidos", "text": "Nombra 3 superhéroes de Marvel o DC en 5 segundos o toma 1 trago."}
    ],
    "mas_que_amigos": [
        {"cat": "mlt", "games": "mlt,mas_que_amigos", "text": "¿Quién es más probable que tire indirectas por historias de Instagram esperando respuesta?"},
        {"cat": "mlt", "games": "mlt,mas_que_amigos", "text": "¿Quién es más probable que coquetee con la mirada sin decir una sola palabra?"},
        {"cat": "flash", "games": "flash,mas_que_amigos", "text": "Di 3 excusas coquetas para acercarte a hablarle a alguien en una fiesta o bebe 2 tragos."},
        {"cat": "flash", "games": "flash,mas_que_amigos", "text": "Nombra 3 canciones perfectas para bailar pegado o toma 2 tragos."}
    ],
    "algo": [
        {"cat": "mlt", "games": "mlt,algo", "text": "¿Quién es más probable que esté revisando ahora mismo si su casi-algo está en línea?"},
        {"cat": "mlt", "games": "mlt,algo", "text": "¿Quién es más probable que invite a salir a {oppositePlayer} después de esta fiesta?"},
        {"cat": "flash", "games": "flash,algo", "text": "Di 3 lugares ideales para un primer beso inolvidable en 5 segundos o bebe 2 tragos."},
        {"cat": "flash", "games": "flash,algo", "text": "Di 3 red flags de un 'casi algo'. Quien las haya sufrido toma 1 trago por cada una."}
    ],
    "novios": [
        {"cat": "versus", "games": "versus,couple,novios", "text": "Duplas mixtas o parejas compiten: gana quien adivine más rápido el color de ojos y cumpleaños del otro. Los perdedores toman 2 tragos."},
        {"cat": "versus", "games": "versus,couple,novios", "text": "¿Qué equipo sincroniza mejor una pose romántica de película en 5 segundos? El grupo vota; el perdedor bebe 2 tragos."},
        {"cat": "flash", "games": "flash,couple,novios", "text": "Di 3 cosas que nunca faltan en una cita perfecta de pareja en 5 segundos o bebe 2 tragos."},
        {"cat": "flash", "games": "flash,couple,novios", "text": "Nombra 3 apodos cariñosos (reales o cursis) o tómate 2 tragos."}
    ],
    "hot": [
        {"cat": "truth", "games": "hot,couple,tod", "text": "{turn}, ¿qué es lo más atrevido que harías esta noche con {oppositePlayer} si nadie más mirara? Responde o toma 3 tragos."},
        {"cat": "truth", "games": "hot,couple,tod", "text": "{turn}, ¿prefieres un beso largo en el cuello o un mordisco suave en los labios?"},
        {"cat": "mlt", "games": "mlt,hot", "text": "¿Quién es más probable que salga de esta fiesta sin camiseta o perdiendo una prenda?"},
        {"cat": "mlt", "games": "mlt,hot", "text": "¿Quién es más probable que bese mejor según la vibra que da hoy?"},
        {"cat": "versus", "games": "versus,hot", "text": "Desafío Hot: Cada equipo elige una pareja chico-chica para hacerse el cumplido más sensual. El grupo vota al ganador; el perdedor bebe 3 tragos."},
        {"cat": "flash", "games": "flash,hot", "text": "Di 3 partes del cuerpo súper sensibles para besar en 5 segundos o toma 2 tragos."},
        {"cat": "flash", "games": "flash,hot", "text": "Nombra 3 lugares atrevidos donde te gustaría que te besaran ahora o toma 2 tragos."}
    ],
    "sex": [
        {"cat": "dare", "games": "hot,couple,tod,sex", "text": "{turn}, simula durante 5 segundos la cara o sonido que haces justo antes de llegar al clímax o tómate un shot doble."},
        {"cat": "dare", "games": "hot,couple,tod,sex", "text": "{turn}, describe al oído de {oppositePlayer} tu fantasía más explícita en 10 segundos o bebe 4 tragos."},
        {"cat": "versus", "games": "versus,hot,sex", "text": "Sin filtro por equipos: El equipo que nombre más posturas del Kamasutra por turnos en 20 segundos gana. El otro equipo bebe 3 tragos."},
        {"cat": "versus", "games": "versus,hot,sex", "text": "Ronda picante: El equipo cuyo integrante confiese el lugar más loco donde tuvo sexo gana. El equipo perdedor toma 3 tragos."},
        {"cat": "flash", "games": "flash,hot,sex", "text": "Di 3 juguetes o accesorios eróticos en 5 segundos o bebe 3 tragos."},
        {"cat": "flash", "games": "flash,hot,sex", "text": "Nombra 3 posturas sexuales favoritas sin dudar en 5 segundos o toma 3 tragos."}
    ]
}

for k_ext, lst_ext in EXTRA_REINFORCEMENTS.items():
    NEW_CURATED_CARDS[k_ext].extend(lst_ext)

for intensity_id, cards_to_add in NEW_CURATED_CARDS.items():
    existing_all = {c['text'].strip().lower() for lst in game_data['cards'].values() for c in lst}
    for card_def in cards_to_add:
        cat = card_def['cat']
        if cat not in game_data['cards']:
            game_data['cards'][cat] = []
        txt_clean = card_def['text'].strip()
        if txt_clean.lower() not in existing_all:
            entry = {
                "games": card_def['games'],
                "text": txt_clean,
                "intensity": intensity_id,
                "genderTarget": detect_gender_requirement(txt_clean),
                "curatedNew": True
            }
            game_data['cards'][cat].append(entry)
            existing_all.add(txt_clean.lower())

review_list = []
for cat, items in game_data['cards'].items():
    for it in items:
        if it.get('curatedNew'):
            review_list.append({
                "intensity": it['intensity'],
                "category": cat,
                "games": it.get('games', ''),
                "genderPair": it.get('genderTarget', 'none') != 'none',
                "text": it['text']
            })

# Guardar game_data.json, labels.json y lista de revisión
with open(GAME_DATA_PATH, 'w', encoding='utf-8') as f:
    json.dump(game_data, f, ensure_ascii=False, indent=2)

with open(LABELS_PATH, 'w', encoding='utf-8') as f:
    json.dump(labels_data, f, ensure_ascii=False, indent=2)

with open(REVIEW_LIST_PATH, 'w', encoding='utf-8') as f:
    json.dump(review_list, f, ensure_ascii=False, indent=2)

# Estadísticas de verificación
counts = Counter()
for cat, items in game_data['cards'].items():
    for it in items:
        counts[it['intensity']] += 1

print("=== DISTRIBUCIÓN FINAL POR INTENSIDAD ===")
for lvl in INTENSITY_LEVELS:
    print(f"  {lvl['id']:16s} ({lvl['name']}): {counts[lvl['id']]} cartas")
print(f"Total cartas nuevas añadidas para revisión: {len(review_list)}")
print(f"Total general en game_data.json: {sum(counts.values())}")
