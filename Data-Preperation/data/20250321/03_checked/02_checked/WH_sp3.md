# Webdienst

## Hinweis

Ihnen stehen zwei Möglichkeiten zur Verfügung, Ihre Clients an unseren Webdienst anzubinden:


-  Der **Produktions- Webdienst** unter der Adresse www.marktstammdatenregister.de/MaStRApi ist öffentlich verfügbar. Er dient dazu, externe Systeme an das Marktstammdatenregister anzubinden.

-  Der **Test- Webdienst** unter der Adresse test.marktstammdatenregister.de/MaStRApi ist nicht öffentlich verfügbar. Er dient dazu, Prozesse insbesondere die Netzbetreiberprüfung zu testen. Alle Netzbetreiber, die Zugriff auf das Testsystem des Marktstammdatenregister haben, können diesen Dienst uneingeschränkt für ihre Tests nutzen.


Interessierten Nutzern wird ein Entwicklungssystem angeboten. Auf dem Entwicklungsystem werden neue Funktionen schneller bereitgestellt, als auf den anderen Systemen. Weitere Informationen dazu können über den Support erhalten werden.


## Allgemeine Informationen
Antworten auf häufig gestellte Fragen zur Funktionalität des Webdienstes finden Sie [hier](https://www.marktstammdatenregister.de/MaStRHilfe/subpages/webdienst.html#faqs).

Allgemeine Hinweise und Antworten zum Marktstammdatenregister finden Sie [hier](https://www.marktstammdatenregister.de/MaStRHilfe/subpages/faq.html).

### **Für Microsoft.NET:**
Bitte wählen Sie im Visual Studio "Service Referenz hinzufügen" und geben Sie die im ZIP-Archiv hinterlegte WSDL-Datei an. Alternativ können Sie auch das Util "svcutil.exe Api.svc?wsdl" verwenden.

### **Für JAVA:**
Bitte schauen Sie auf folgende Dokumentation, um Hilfe bei der Erstellung eines Clients zu erhalten:
[Oracle Dokumentation](https://docs.oracle.com/cd/E17802_01/webservices/webservices/reference/tutorials/wsit/doc/Examples_glassfish6.html)

### **Für PHP:**
Bitte schauen Sie auf folgende Dokumentation, um Hilfe bei der Erstellung eines Clients zu erhalten: [PHP Manual](http://php.net/manual/de/class.soapclient.php)

### Prozessbeschreibung Netzbetreiberprüfung 
Die **Prozessbeschreibung der Netzbetreiberprüfung** über den Webdienst können Sie den folgenden Dokumenten entnehmen:

- [Prozessbeschreibung Netzbetreiberprüfung (PDF, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Netzbetreiberpruefung_ueber_Webdienste_im_MaStR.pdf)
- [Netzbetreiberprüfungsrelevante Daten Version 24.2 (Excel, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Netzbetreiberpruefungsrelevante_Daten_Version_24.2.xlsx)

## Webdienst Version 24.2.139

### Zur Unterstützung

... bei der Programmierung der Schnittstelle für das Marktstammdatenregister stellen wir Ihnen auf dieser Internetseite einige Informationen zur Verfügung.

Unter den folgenden Links können Sie auf die **Dienstbeschreibung** des Webdienstes als WSDL-Datei inkl. XSD-Schema zugreifen:

#### Test-Webdienst

[Dienstbeschreibung Test Version 24.2.139 (ZIP, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Dienstbeschreibung_Test_Version24.2.139.zip)

oder

[https://test.marktstammdatenregister.de/​MaStRAPI/wsdl/mastr.wsdl](https://test.marktstammdatenregister.de/MaStRAPI/wsdl/mastr.wsdl)

#### Test-Webdienst ab dem 01.04.2025

[Dienstbeschreibung Test Version 25.1.152 (ZIP, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Dienstbeschreibung_Test_Version25.1.152.zip)

oder

[https://test.marktstammdatenregister.de/​MaStRAPI/wsdl/mastr.wsdl](https://test.marktstammdatenregister.de/MaStRAPI/wsdl/mastr.wsdl)

#### Produktions-Webdienst

[Dienstbeschreibung Produktion Version 24.2.139 (ZIP, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Dienstbeschreibung_Produktion_Version24.2.139.zip)

oder

[https://www.marktstammdatenregister.de/​MaStRAPI/wsdl/mastr.wsdl](https://www.marktstammdatenregister.de/MaStRAPI/wsdl/mastr.wsdl)

#### Produktions-Webdienst ab dem 03.04.2025

[Dienstbeschreibung Produktion Version 25.1.152 (ZIP, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Dienstbeschreibung_Produktion_Version25.1.152.zip)

oder

[https://www.marktstammdatenregister.de/​MaStRAPI/wsdl/mastr.wsdl](https://www.marktstammdatenregister.de/MaStRAPI/wsdl/mastr.wsdl)

### **Erklärung:**

-  WSDL – Web Services Description Language – ist eine plattform- , programmiersprachen-  und protokollunabhängige Beschreibungssprache für Netzwerkdienste.
- XSD – XML Schema – beschreibt in einer komplexen Schemasprache Datentypen, einzelne XML-Schema-Instanzen (Dokumente) und Gruppen solcher Instanzen, zum Beispiel eine WSDL-Datei.

### Dokumente zur Beschreibung der Testumgebung
Die **Beschreibung der Testumgebung** kann als Konzept des Webdienstes und Objektdefinition hier heruntergeladen werden:

[Dokumentation MaStR Webdienste (PDF, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/2024-10-01%20Dokumentation%20MaStR%20Webdienste%20V24.2.pdf)
[Objektmodell - Fachliche Ansicht (PDF, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Objektmodell-Fachliche_Ansicht_V1.3.2.pdf)
[Datendefinition MaStR-Zugang und Marktakteure Version 24.2 (Excel, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/MaStR_Datendefinition_MaStR-Zugang_und_Marktakteur_Version_24.2.xlsx)
[Datendefinition Einheit und Gruppierungsobjekte Version 24.2 (Excel, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/MaStR_Datendefinition_Einheit_und_Gruppierungsobjekte_Version_24.2.xlsx)
[Datendefinition Netze und Lokationen Version 24.2 (Excel, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/MaStR_Datendefinition_Netze_und_Lokationen_Version_24.2.xlsx)

### API-Dokumentation
**Weitere Informationen** können Sie auch unserer automatisch generierten **[API Dokumentation V24.2.139](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Funktionen_MaStR_Webdienste_V24.2.139.html)** und **[API Dokumentation V25.1.152](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/Funktionen_MaStR_Webdienste_V25.1.152.html)** entnehmen. Zusätzlich können Sie die Datei **[WSDL Patchnotes V25.1.152 (Excel, Datei ist nicht barrierefrei)](https://www.marktstammdatenregister.de/MaStRHilfe/files/webdienst/WSDL_Patchnotes_V25.1.152.xlsx)** nutzen, die Ihnen eine Übersicht über die Änderungen an der WSDL geben soll.
