# Anleitung zur Datenfilterung im Marktstammdatenregisters

# Allgemeine Hinweise:


- Verwenden Sie die „Erweiterte Einheitenübersicht“ für die Filterung von öffentlichen Einheitendaten. Diese Einheitenübersicht stellt wesentlich mehr Möglichkeiten zur Auswertung zur Verfügung als die „Aktuelle Einheitenübersicht“. 
- Die Anlagenbetreiber haben für die Registrierung nach der Inbetriebnahme der Anlage einen Monat Zeit. Daher können die Daten des letzten Monats noch unvollständig sein. Das Marktstammdatenregister bildet den tagesaktuellen Registrierungsstand ab.

Filterergebnisse werden als Listen angezeigt. Der Filterbereich befindet sich oberhalb der Listenansicht und erlaubt es dem Nutzer, Filter zu setzen und wieder zu entfernen. Abschließend muss der Nutzer den Filter übernehmen. Um die Ergebnisse anzeigen zu lassen, muss die Liste geladen werden. Das Ergebnis kann als CSV-Tabelle exportiert werden. Leistungswerte können auch direkt aufsummiert werden.

![](https://www.marktstammdatenregister.de/tmp/dec10d7f-3bd9-445b-9a4d-9b3bbbf5bf27/images/37862ac02c89de6c2cf21dcbe9e1578d064f6efe1b931ee71f041f77a5c8487e.jpg)

# Auswertung von Stromerzeugungseinheiten

Vor der Datenfilterung sind Überlegungen zu treffen, welchen Einheiten genau angezeigt werden sollen. Die Hauptkriterien sind hierbei

- Energieträger

- Räumliche Eingrenzung

- Zeitliche Eingrenzung

- Anlagengröße

- Betriebsstatus

Nachfolgend werden für die Hauptkriterien die zur Verfügung stehenden Filter aufgelistet. Dabei wird nach den häufigsten und nach sonstigen Filtern unterschieden. Für typische Datenanfragen werden exemplarisch die Filterkombinationen vorgestellt.

![](https://www.marktstammdatenregister.de/tmp/dec10d7f-3bd9-445b-9a4d-9b3bbbf5bf27/images/1625f2580ed5039ec91e3461a296fd3a6bb1592ace85b604ad5c935867e4a66a.jpg)

# Beispiel 1

Balkonkraftwerke (Steckerfertige Solaranlagen), die im Jahr 2023 in Bonn in Betrieb genommen wurden

![](https://www.marktstammdatenregister.de/tmp/dec10d7f-3bd9-445b-9a4d-9b3bbbf5bf27/images/98600c3c742a659b02576b55ebae7b41bf47f61ea5171804a1d10a80d4f10afa.jpg)

# Filterlink:

[http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinh](http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinh) eitenuebersicht?filter=Lage%20der%20Einheit~eq~%272961%27 $\\tilde{}$ and~Inbetriebnahmedatu m%20der%20Einheit~lt~%2701.01.2024%27 $\\sim$ and~Inbetriebnahmedatum%20der%20Einheit ~gt~%2731.12.2022%27~and~Ort~eq~%27Bonn%27

# Beispiel 2

Windenergieanlagen in Bayern, die seit Januar 2020 genehmigt wurden (Zeitreihe).

![](https://www.marktstammdatenregister.de/tmp/dec10d7f-3bd9-445b-9a4d-9b3bbbf5bf27/images/0ae95ea3906fb37ab2e90f801d78a612960a0630c1b88c2ab3e38023fcf8ffa5.jpg)

# Filterlink:

[http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinh](http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinh) eitenuebersicht?filter=Energietr%C3%A4ger~eq~%272497%27~and~Lage%20der%20Einhe it~eq~%27888%27~and~Bundesland~eq~%271403%27~and~BetriebsStatus~eq~%2735%2C31%27~and~Genehmigungsdatum~gt~%2731.12.2019%27

# Beispiel 3

Freiflächen-PV-Anlagen mit einer Leistung größer 1 MW, die aktuell in Deutschland in Betrieb sind.

![](https://www.marktstammdatenregister.de/tmp/dec10d7f-3bd9-445b-9a4d-9b3bbbf5bf27/images/e7958929c6185a096044bfd4132a465acbd6b778cb3d17363600171ef0db3f2c.jpg)

# Filterlink:

[http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinh](http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinh) eitenuebersicht?filter=Land~eq~%2784%27~and~Energietr%C3%A4ger~eq~%272495%27~ and~Nettonennleistung%20der%20Einheit~gt~%271000%27 $\\sim$ and~Lage%20der%20Einheit~ eq~%27852%27~and~Betriebs-Status~eq~%2735%27