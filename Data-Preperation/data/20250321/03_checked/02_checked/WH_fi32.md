# Anleitung zur Datenfilterung im Marktstammdatenregisters

## Allgemeine Hinweise:


- Verwenden Sie die „Erweiterte Einheitenübersicht“ für die Filterung von öffentlichen Einheitendaten. Diese Einheitenübersicht stellt wesentlich mehr Möglichkeiten zur Auswertung zur Verfügung als die „Aktuelle Einheitenübersicht“. 
- Die Anlagenbetreiber haben für die Registrierung nach der Inbetriebnahme der Anlage einen Monat Zeit. Daher können die Daten des letzten Monats noch unvollständig sein. Das Marktstammdatenregister bildet den tagesaktuellen Registrierungsstand ab.

Filterergebnisse werden als Listen angezeigt. Der Filterbereich befindet sich oberhalb der Listenansicht und erlaubt es dem Nutzer, Filter zu setzen und wieder zu entfernen. Abschließend muss der Nutzer den Filter übernehmen. Um die Ergebnisse anzeigen zu lassen, muss die Liste geladen werden. Das Ergebnis kann als CSV-Tabelle exportiert werden. Leistungswerte können auch direkt aufsummiert werden.


## Auswertung von Stromerzeugungseinheiten

Vor der Datenfilterung sind Überlegungen zu treffen, welchen Einheiten genau angezeigt werden sollen. Die Hauptkriterien sind hierbei

- Energieträger

- Räumliche Eingrenzung

- Zeitliche Eingrenzung

- Anlagengröße

- Betriebsstatus

Nachfolgend werden für die Hauptkriterien die zur Verfügung stehenden Filter aufgelistet. Dabei wird nach den häufigsten und nach sonstigen Filtern unterschieden. Für typische Datenanfragen werden exemplarisch die Filterkombinationen vorgestellt.

### Kriterien und Filter für das Marktstammdatenregister  

#### 1. Energieträger
**Häufig verwendete Filter:**  
- Biomasse  
- Braunkohle  
- Erdgas  
- Kernenergie  
- Solare Strahlungsenergie  
- Speicher  
- Steinkohle  
- Wasser  
- Wind  

**Sonstige Filter:**  
- Andere Gase  
- Druck aus Gasleitungen  
- Druck aus Wasserleitungen  
- Geothermie  
- Grubengas  
- Klärschlamm  
- Mineralölprodukte  
- Nicht biogener Abfall  
- Solarthermie  
- Wärme  
- Wasserstoff  


#### 2. Räumliche Eingrenzung
**Häufig verwendete Filter:**  
- Bundesland  
- Gemeinde  
- Landkreis  
- Ort  
- Postleitzahl  
- Straße  

**Sonstige Filter:**  
- Land  
- Gemeindeschlüssel  
- Koordinate: Breitengrad (WGS84)  
- Koordinate: Längengrad (WGS84)  
- Flurstück  
- Gemarkung  


#### 3. Zeitliche Eingrenzung
**Häufig verwendete Filter:**  
- Inbetriebnahmedatum der Einheit  
- Genehmigungsdatum der Einheit  
- Registrierungsdatum der Einheit  

**Sonstige Filter:**  
- Datum der endgültigen Stilllegung  
- Datum der geplanten Inbetriebnahme  
- Inbetriebnahmedatum der EEG-Anlage  
- Inbetriebnahmedatum der KWK-Anlage  
- Registrierungsdatum der EEG-Anlage  
- Registrierungsdatum der Genehmigung  
- Registrierungsdatum der KWK-Anlage  


#### 4. Anlagengröße
**Häufig verwendete Filter:**  
- Bruttoleistung der Einheit  
- Nettoleistung der Einheit  

**Sonstige Filter:**  
- Anzahl der Solarmodule  
- EEG-Installierte Leistung  
- Elektrische KWK-Leistung  
- Nutzbare Speicherkapazität in kWh  
- Thermische Nutzleistung in kW  


#### 5. Betriebs-Status
**Häufig verwendete Filter:**  
- In Betrieb  
- In Planung  

**Sonstige Filter:**  
- Vorübergehend stillgelegt  
- Endgültig stillgelegt  

### Beispiel 1

Balkonkraftwerke (Steckerfertige Solaranlagen), die im Jahr 2023 in Bonn in Betrieb genommen wurden

Filterlink:

[http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinheitenuebersicht?filter=Lage%20der%20Einheit~eq~%272961%27~and~Inbetriebnahmedatum%20der%20Einheit~lt~%2701.01.2024%27~and~Inbetriebnahmedatum%20der%20Einheit~gt~%2731.12.2022%27~and~Ort~eq~%27Bonn%27](http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinheitenuebersicht?filter=Lage%20der%20Einheit~eq~%272961%27~and~Inbetriebnahmedatum%20der%20Einheit~lt~%2701.01.2024%27~and~Inbetriebnahmedatum%20der%20Einheit~gt~%2731.12.2022%27~and~Ort~eq~%27Bonn%27) eitenuebersicht?filter=Lage%20der%20Einheit~eq~%272961%27 ~ and~Inbetriebnahmedatu m%20der%20Einheit~lt~%2701.01.2024%27 ~ and~Inbetriebnahmedatum%20der%20Einheit ~gt~%2731.12.2022%27~and~Ort~eq~%27Bonn%27

### Beispiel 2

Windenergieanlagen in Bayern, die seit Januar 2020 genehmigt wurden (Zeitreihe).

Filterlink:

[http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinheitenuebersicht?filter=Energietr%C3%A4ger~eq~%272497%27~and~Lage%20der%20Einheit~eq~%27888%27~and~Bundesland~eq~%271403%27~and~Betriebs-Status~eq~%2735%2C31%27~and~Genehmigungsdatum~gt~%2731.12.2019%27](http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinheitenuebersicht?filter=Energietr%C3%A4ger~eq~%272497%27~and~Lage%20der%20Einheit~eq~%27888%27~and~Bundesland~eq~%271403%27~and~Betriebs-Status~eq~%2735%2C31%27~and~Genehmigungsdatum~gt~%2731.12.2019%27) eitenuebersicht?filter=Energietr%C3%A4ger~eq~%272497%27~and~Lage%20der%20Einhe it~eq~%27888%27~and~Bundesland~eq~%271403%27~and~BetriebsStatus~eq~%2735%2C31%27~and~Genehmigungsdatum~gt~%2731.12.2019%27

### Beispiel 3

Freiflächen-PV-Anlagen mit einer Leistung größer 1 MW, die aktuell in Deutschland in Betrieb sind.

Filterlink:

[http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinheitenuebersicht?filter=Land~eq~%2784%27~and~Energietr%C3%A4ger~eq~%272495%27~and~Nettonennleistung%20der%20Einheit~gt~%271000%27~and~Lage%20der%20Einheit~eq~%27852%27~and~Betriebs-Status~eq~%2735%27](http://www.marktstammdatenregister.de/MaStR/Einheit/Einheiten/ErweiterteOeffentlicheEinheitenuebersicht?filter=Land~eq~%2784%27~and~Energietr%C3%A4ger~eq~%272495%27~and~Nettonennleistung%20der%20Einheit~gt~%271000%27~and~Lage%20der%20Einheit~eq~%27852%27~and~Betriebs-Status~eq~%2735%27) eitenuebersicht?filter=Land~eq~%2784%27~and~Energietr%C3%A4ger~eq~%272495%27~ and~Nettonennleistung%20der%20Einheit~gt~%271000%27 ~ and~Lage%20der%20Einheit~ eq~%27852%27~and~Betriebs-Status~eq~%2735%27