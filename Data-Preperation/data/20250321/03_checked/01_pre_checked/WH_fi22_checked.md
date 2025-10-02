# MaStR-Nummernkonzept

Die Nummern für Einheiten, Gruppierungsobjekte und Marktakteure im MaStR bestehen aus


- einem Präfix aus drei Buchstaben, der die Marktfunktion kennzeichnet, 
- einer Versionsnummer (beginnend mit „9“),


- zehn zufälligen Ziffern und


- einer abschließenden Prüfziffer.

Bei Marktakteuren können zur Abgrenzung der Marktrollen zwei „sprechende“ Buchstaben als Suffixe angehängt werden.

# Beispiel:

Stromnetzbetreiber in seiner Marktrolle als Anschlussnetzbetreiber SNB 9 0123456789 8 AN

Akteur im Gasmarkt in seiner Marktrolle als Transportkunde AGM 9 9876543210 8 TK

Anlagenbetreiber (ohne Suffix, da keine unterschiedlichen Marktrollen) ABR 9 1928376452 6

# Ermittlung der Prüfziffer

Die Prüfziffer wird aus den zehn zufälligen Ziffern sowie der Versionsnummer berechnet; die Buchstaben der Präfixe und Suffixe bleiben unberücksichtigt. Für die Berechnung der Prüfziffer wird ein transparentes Verfahren verwendet. Jeder Nutzer des MaStR kann die Prüfziffer zur Verifikation der Nummern in seinem eigenen System verwenden.

Zur Berechnung der Prüfziffer wird das EAN-Verfahren eingesetzt: Abwechselnde Multiplikation der Ziffern mit 3 und $\\backepsilon\\rightarrow$ Summe der Produkte $\\rightarrow$ die Prüfziffer ergänzt das Ergebnis zum nächsten Vielfachen von 10.

(die obigen Prüfziffern sind mit diesem Verfahren berechnet.)

# Nummern für Einheiten, Gruppierungsobjekte und Genehmigungen

Die zugehörigen Definitionen für die verschiedenen Objekte sind dem Dokument -->„MaStR – Datenstruktur (Marktakteure, Einheiten und Gruppierungsobjekte)“ zu entnehmen.

![](https://www.marktstammdatenregister.de/tmp/0b5ec3ba-8bbc-4a37-b2ec-effd9c0c7713/images/5d8bb28c439f221ad210bb1deef25bc7217de4bc0fee090489184aabbfd950f6.jpg)

# Nummern für Marktakteure

Im Nummernsystem des MaStR sind zwei Begriffe, die vielfach synonym verwendet werden, mit unterschiedlichen Bedeutungen belegt:


- „Marktfunktion“ ist im MaStR der übergeordnete Begriff. Natürliche Personen oder Organisationen, die eine Marktfunktion wahrnehmen, werden im MaStR als „Marktakteur“ registriert.


- „Marktrolle“ ist im MaStR der detailliertere Begriff. Er bezeichnet die verschiedenen Rollen, die ein Marktakteur einnehmen kann. Diesen Marktrollen sind insbesondere bei der Marktkommunikation oder bei Datenerhebungen von Bedeutung. Immer wenn die Marktrolle von Bedeutung ist, kann die MaStR-Nummer mit Suffix verwendet werden.

Natürliche Personen und Organisationen können mehrere Marktfunktionen wahrnehmen; dafür erhält die natürliche Person bzw. die Organisation mehrere Marktakteursnummern. Dies ermöglicht unter anderem die Berücksichtigung von Entflechtungs-Anforderungen.

Die Marktakteure geben im MaStR an, welche Marktrollen sie wahrnehmen; sie können dann die entsprechenden Suffixe verwenden. Für einzelne Marktrollen sind abweichende oder zusätzliche Angaben einzutragen (z.B. eine Marktpartner-ID oder eine ggf. andere Adresse).

![](https://www.marktstammdatenregister.de/tmp/0b5ec3ba-8bbc-4a37-b2ec-effd9c0c7713/images/bd7a1c7dd0631c675f055da4bd8c8ab44eef4035b9baf279683d32743b2b5c06.jpg)

![](https://www.marktstammdatenregister.de/tmp/0b5ec3ba-8bbc-4a37-b2ec-effd9c0c7713/images/b33cf9f23671a44c35e10b3c3bbb27ef5be7331471bdb0ba6b6c28d0a7ede14f.jpg)

# MaStR-Zugang und Support-Code

Es ist im MaStR vorgesehen, dass die registrierungsverpflichteten Akteure zunächst einen MaStR-Zugang anlegen, über den eine zentrale Verwaltung der Benutzerkonten und der Marktakteure möglich ist.

Für den MaStR-Zugang wird keine normale MaStR-Nummer vergeben, weil der MaStR-Zugang nur der Vereinfachung der Benutzerverwaltung dient und nicht öffentlich ist. Für den Prozess des Umhängens von Marktakteuren von einem MaStR-Zugang zu einem anderen MaStR-Zugang wird ein Identifikator benötigt. Für diesen Zweck ist dem MaStR-Zugang ein „Support-Code“ zugeordnet.