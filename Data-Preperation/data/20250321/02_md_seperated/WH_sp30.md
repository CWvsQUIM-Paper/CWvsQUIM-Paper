## Bearbeiten des Benutzertyps

![Vorlesen](https://www.marktstammdatenregister.de/MaStRHilfe/img/lautsprecher.png)
Seite vorlesen

### empty

Der Benutzertyp legt fest, ob der Benutzer umfassende Verwaltungsrechte im MaStR-Zugang erhält. Wenn Sie Ihren Benutzer selbst im Marktstammdatenregister registriert haben, dann wird Ihr Benutzer als MaStR-Zugangsadministrator angelegt.

Für Fremdregistrierte Benutzer wird der Benutzertyp bei der Registrierung vom MaStR-Zugangsadministrator bestimmt. Der Benutzertyp kann vom MaStR-Zugangsadministrator nachträglich geändert werden.

### empty

**Hinweis:** Die Benutzerrechte zur Verwaltung von Marktakteuren oder von Einheiten eines Anlagenbetreibers werden nicht durch den Benutzertyp, sondern durch die **Benutzerrollen** festgelegt. Die Benutzerrollen für Marktakteure können in der Detailansicht des jeweiligen Marktakteurs bearbeitet werden. Hinweise hierzu erhalten Sie im Abschnitt [„Benutzerrollen“](https://www.marktstammdatenregister.de/MaStRHilfe/subpages/verwaltungMarktakteurBenutzerrollen.html#ArtenBenutzerrollen).


### Benutzertypen

#### _MaStR-Zugangs-Administrator_

Der MaStR-Zugangs-Administrator ist der Benutzertyp, der über die umfassendsten Berechtigungen der Benutzer eines MaStR-Zugangs verfügt. Der MaStR-Zugangs-Administrator kann Marktakteure und zusätzliche Benutzer im MaStR-Zugang (fremd-) registrieren und verwalten. Dabei gehört es insbesondere zur Benutzerverwaltung, den Benutzern eines MaStR-Zugangs bzw. Marktakteurs Benutzerrollen zuzuweisen.

Wenn ein Benutzer einen MaStR-Zugang neu registriert, dann wird er automatisch zu dessen MaStR-Zugangs-Administrator. Dadurch ist sichergestellt, dass nach erfolgreicher erster Registrierung sofort eine Selbstverwaltung des MaStR-Zugangs möglich ist. Jeder andere Benutzer eines MaStR-Zugangs kann durch einen MaStR-Zugangs-Administrator als zusätzlicher MaStR-Zugangs-Administrator bestimmt werden.

Es muss stets mindestens ein MaStR-Zugangs-Administrator zu einem MaStR-Zugang eingerichtet sein – der letzte verbleibende MaStR-Zugangs-Administrator zu einem MaStR-Zugang kann daher nicht gelöscht werden.

#### _Standardbenutzer_

Standardbenutzer können Lese- und Schreibrechte an den Daten von Marktakteuren erhalten. Die Rechte an den Daten von Marktakteuren werden von MaStR-Zugangs-Administratoren vergeben.

#### _Webdienst-Benutzer_

Der Webdienst-Benutzer wird durch den MaStR-Zugangs-Administrator auf der Weboberfläche des MaStR registriert und verwaltet. Für den Webdienst-Benutzer selbst ist ein Zugang zur Weboberfläche des MaStR jedoch nicht vorgesehen. Stattdessen erhält er Zugang zur MaStR-Schnittstelle, über die die Akteure des Energiemarktes automatisiert auf Daten des MaStR zugreifen können. Mit der Registrierung wird für den Webdienst-Benutzer ein API-Key generiert, mit dessen Hilfe für den Webdienst-Benutzer eine Authentifizierung beim Zugriff auf das MaStR mithilfe einer API-Anwendung realisiert werden kann.

### Ändern des Benutzertyps bei bestehenden Benutzern

MaStR-Zugangs-Administratoren können den Benutzertyp der Benutzer im MaStR-Zugang jederzeit ändern.

Zum Ändern des Benutzertyps eines bestehenden Benutzers wählen Sie im Benutzermenü    die Funktion „MaStR-Zugang ansehen“. Im Reiter Benutzer finden Sie eine Liste der Benutzer Ihres MaStR-Zugangs.

Klicken Sie auf den Eintrag des Benutzers, den Sie bearbeiten möchten. Damit öffnet sich die Detailansicht des Benutzers. Nach dem Klicken auf die Schaltfläche Bearbeiten können Sie den Benutzer bearbeiten. Den Benutzertyp können Sie ändern, in dem Sie den Eintrag unter „Soll der neue Benutzer umfassende Rechte im MaStR erhalten?“ ändern. Schließen Sie die Bearbeitung abschließend durch Klicken auf die Schaltfläche Speichern ab.

### Hinweise:

- In Ihrem MaStR-Zugang muss immer mindestens ein MaStR-Zugangs-Administrator angelegt sein. Das Ändern des Benutzertyps des letzten Benutzers in einen Standardbenutzer wird deshalb vom System verhindert.
- Webdienst-Benutzer können nicht in andere Benutzerarten geändert werden. Legen Sie einen neuen Standardbenutzer oder MaStR-Zugangs-Administrator an, wenn Sie einen zusätzlichen Benutzer benötigen.