import os
import re
from datetime import datetime
import requests
from openai import OpenAI


def create_folder(folder_path, verbose=False):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        if verbose:
            print(f"Ordner '{folder_path}' wurde erfolgreich erstellt.")
    else:
        if verbose:
            print(f"Der Ordner '{folder_path}' existiert bereits.")
    return folder_path


def get_current_datetime_formatted():
    return datetime.now().strftime("%Y%m%d-%H%M")


def get_current_date_formatted():
    return datetime.now().strftime("%Y%m%d")


def get_single_character_input(display_text="Please enter the answer: ", valid_characters: str = None,
                               emtpy_allowed: bool = False):
    while True:
        answer = input(display_text)
        if emtpy_allowed and answer.strip() == "":
            break
        elif answer.strip() in valid_characters and len(answer.strip()) == 1:
            break
    return answer.strip()


def find_substring_context(x, m):
    index = x.find(m)
    if index == -1:
        return None  # Falls m nicht in x enthalten ist

    start = max(0, index - 10)
    end = min(len(x), index + len(m) + 20)

    return x[start:end]


def is_valid_url(url, verbose=False):
    # Wenn die URL mit 'www.' beginnt, fügen wir 'http://' hinzu
    if url.startswith('www.'):
        url = 'http://' + url

    try:
        # Versucht, die URL zu erreichen
        response = requests.get(url, timeout=10)

        # Überprüft den Statuscode der Antwort
        if response.status_code == 200 and response.content:
            if "Es ist ein Fehler aufgetreten." in str(response.content) and "Fehlerseite" in str(
                    response.content) and "ige URL ein oder gehen Sie zur" in str(response.content):
                return False
            else:
                return True  # Die URL ist gültig und gibt einen 200 OK Status zurück
        else:
            if verbose:
                print(f"Fehler: {response.status_code} - {url}")
            return False  # Die URL gibt einen Fehlercode zurück
    except requests.exceptions.RequestException as e:
        # Falls ein Fehler bei der Anfrage auftritt (z.B. 404 oder Timeout)
        if verbose:
            print(f"Fehler beim Zugriff auf die URL: {e}")
        return False


def markdown_line_cleanup(markdown_line):
    # bring structure into heading
    if markdown_line.startswith("#"):
        num_hash = get_single_character_input(f"{markdown_line} | How many #? (r to remove line)",
                                              valid_characters='0123456789r')
        if num_hash == 'r':
            return -1
        else:
            markdown_line = re.sub(r'#+', '#', markdown_line)
            markdown_line = markdown_line.replace("#", "#" * int(num_hash))

    # check links
    if "http" in markdown_line:
        matches = re.findall(r"\(((?:https?://|www\.)[^\)]+)\)", markdown_line)
        if matches:
            for m in matches:
                if not is_valid_url(m):
                    url = input(f"Enter valid url for {m} (r = remove line):")
                    if url == "r":
                        return -1
                    else:
                        markdown_line = markdown_line.replace(m, url)

    matches = re.findall(r"(\$.*?\$)", markdown_line)
    if matches:
        matches = set(matches)
        for m in matches:
            new_text = input(
                f"Text: {find_substring_context(markdown_line, m)} | Line: {markdown_line} | Enter new text")
            markdown_line = markdown_line.replace(m, new_text)
    return markdown_line


def faq_to_user_question(question: str, category: str, api_key: str, model: str = "gpt-4o-mini"):
    def __get_openai_client(a_k):
        return OpenAI(api_key=a_k)

    openai_client = __get_openai_client(api_key)

    system_message1 = (
        "Generiere den Text einer realistischen Nachricht von einem Nutzer des Marktstammdatenregisters (MaStR) "
        "an einen Chatbot des MaStR. Die generierte Nachricht soll dabei die gegebene Frage stellen, jedoch nicht "
        "wörtlich, sondern umformuliert. Die Nachricht soll folgende Eigenschaften haben: "
        "formal, höflich, mit Grußformeln (denke dir notfalls zufällige Personendaten aus), zusätzliche Infos "
        "und ca. 250-400 Zeichen. Antworte nur mit der generierten Nachricht.")
    assistant_messages1 = [("Sehr geehrte Damen und Herren, \nmein Mann ist vor 3 Wochen verstorben. "
                            "Er war der Betreiber unserer Solaranlage. Wie soll ich mich verhalten, "
                            "damit die Anlage weiterhin richtig registriert ist? " 
                            "\nIch danke Ihnen im Voraus. \nMit freundlichen Grüßen \nSabine Süsel"),
                           "Sehr geehrtes MaStR-Team, \nich würde mich freuen, wenn Sie mir mitteilen könnten, welche "
                           "Daten für eine Registrierung notwendig sind. Ich bin immer ein bisschen vorsichtig bezüglich "
                           "des Datenschutzes und möchte nur die notwendigen Daten eingeben. "
                            "\nFreundliche Grüße \nMax Mustermann"]

    system_message2 = (
        "Generiere den Text einer realistischen Nachricht von einem Nutzer des Marktstammdatenregisters (MaStR)"
        "an einen Chatbot des MaStR. Die generierte Nachricht soll dabei die gegebene Frage stellen, jedoch nicht "
        "wörtlich, sondern umformuliert. Die Nachricht soll folgende Eigenschaften haben: "
        "informal, höflich und kompakt. Antworte nur mit der generierten Nachricht.")
    assistant_messages2 = [
        "Guten Tag, wie kann ich eine Einheit auf mich übertragen, wenn der vorherige Besitzer verstorben ist? Danke für die Hilfe.",
        "Hey, ich habe mal eine Interessensfrage: Welche Daten werden im MaStR registriert? Grüße"]

    system_message3 = (
        "Generiere den Text einer realistischen Nachricht von einem Nutzer des Marktstammdatenregisters (MaStR)"
        "an einen Chatbot des MaStR. Die generierte Nachricht soll dabei die gegebene Frage stellen, jedoch nicht "
        "wörtlich, sondern umformuliert. Die Nachricht soll folgende Eigenschaften haben: "
        "informal, kompakt und etwas unhöflich. Antworte nur mit der generierten Nachricht.")
    assistant_messages3 = [
        "Ich fordere Sie hiermit auf, die Anlage SEExxx wegen Tod des Betreibers auf mich zu übertragen!",
        "Was für Daten muss man bei dem Bürokratieregister angeben? Das ist viel zu kompliziert!",
        "Nichts klappt... Ich will einfach nur wissen, ob meine Anlage erfolgreich registriert wurde."]

    user_message = f'Kategorie: [{category}] \nFrage: [{question}]'
    system_messages = [system_message1, system_message2, system_message3]
    assistant_messages = [assistant_messages1, assistant_messages2, assistant_messages3]

    answers = []

    for system_message, assistant_message in zip(system_messages, assistant_messages):
        assistant_message_list = [{"role": "assistant", "content": msg} for msg in assistant_message]
        messages = [
            {"role": "system",
             "content": system_message
             },
            {"role": "user",
             "content": user_message
             },
        ]
        messages.extend(assistant_message_list)
        completion = openai_client.chat.completions.create(
            model=model,
            messages=messages,
            stream=False,
            max_tokens=200
        )
        answer = completion.choices[0].message.content
        print(answer)
        answers.append(answer)

    return answers
