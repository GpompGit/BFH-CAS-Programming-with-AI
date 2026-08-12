---
name: implement-issue
description: >
  Vollständige End-to-End-Umsetzung eines GitHub-Issues anhand seiner Nummer:
  Issue laden, Branch anlegen, Code schreiben, Tests, Self-Review und Pull Request.
  Nutze diesen Skill IMMER, wenn der User ein Issue "implementieren", "umsetzen"
  oder "erledigen" will und dabei eine Issue-Nummer nennt
  (z. B. "implementiere Issue 1", "mach Issue #7 fertig", "/implement-issue 3") —
  auch wenn das Wort "Skill" nicht explizit fällt.
argument-hint: [issue-number]
allowed-tools: >
  Bash(gh issue view:*), Bash(gh pr create:*), Bash(gh pr view:*),
  Bash(git checkout:*), Bash(git add:*), Bash(git commit:*),
  Bash(git push:*), Bash(git status:*), Bash(mvn:*), Bash(ng:*),
  Read, Write, Edit, Grep, Glob
---

# implement-issue — End-to-End Issue-Umsetzung

Setzt das GitHub-Issue **#$ARGUMENTS** vollständig um — von der Analyse bis zum
fertigen Pull Request. Halte dich strikt an die Reihenfolge unten und
überspringe keinen Schritt.

## Schritt 1 — Issue laden & verstehen

```bash
gh issue view $ARGUMENTS --repo dfme/budget-buddy
```

Lies **Beschreibung**, **Acceptance Criteria**, **Definition of Done** und
**Abhängigkeiten**. Behandle die Acceptance Criteria als verbindlichen Vertrag.

**Abbruchregel:** Ist unter *Blocked by* ein offenes Issue eingetragen, STOPPE
und melde dem User den Blocker — fang nicht an zu coden.

## Schritt 2 — Plan vorlegen (Human-in-the-Loop)

Bevor du Code schreibst, präsentiere kurz:

- **Branch-Name** im Format `feature/<ISSUE-ID>-<kurz-slug>`
  (z. B. `feature/INFRA-01-spring-boot-skeleton`)
- Liste der Dateien, die du anlegen/ändern wirst
- Wie du jedes Acceptance Criterion erfüllen willst

Warte auf eine Bestätigung des Users ("ja"/"weiter"), bevor du fortfährst.
Sind Acceptance Criteria unklar → **nachfragen statt raten**.

## Schritt 3 — Branch anlegen

```bash
git checkout -b feature/<ISSUE-ID>-<kurz-slug>
```

## Schritt 4 — Implementieren

Setze die Acceptance Criteria der Reihe nach um. Beachte die Projekt-Konventionen:

- **Backend:** Spring Boot / Maven, Package-Struktur unter `com.budgetbuddy/`
  (`auth/`, `transaction/`, `categorization/`, `budget/`, `report/`)
- **Frontend:** Angular
- **Secrets** niemals hardcoden — immer über `${ENV_VAR}`-Referenzen
- Neue API-Endpoints mit OpenAPI-Annotation versehen (Swagger-Sichtbarkeit)

## Schritt 5 — Tests & Build (muss grün sein)

Mindestens der **Happy Path** ist durch einen automatisierten Test abgedeckt
(JUnit im Backend, Playwright im Frontend). Dann:

```bash
mvn package    # Backend
ng build       # Frontend (falls betroffen)
```

Ist der Build rot, behebe die Ursache, bevor du weitergehst — kein PR auf rotem Build.

## Schritt 6 — Self-Review

Lass den eingebauten Skill laufen und behebe die Funde:

```
/code-review high
```

## Schritt 7 — Commit & Pull Request

```bash
git add -A
git commit -m "<ISSUE-ID>: <kurze, präzise Beschreibung>"
git push -u origin feature/<ISSUE-ID>-<kurz-slug>
gh pr create --fill --base main
```

Der PR-Body muss `Closes #$ARGUMENTS` enthalten (verknüpft & schliesst das Issue)
und die Definition-of-Done-Punkte als abgehakte Checkliste auflisten.

## Definition of Done (vor dem PR prüfen)

- [ ] Alle Acceptance Criteria des Issues erfüllt
- [ ] `mvn package` und ggf. `ng build` laufen fehlerfrei durch
- [ ] Neue Endpoints in Swagger UI sichtbar (OpenAPI-Annotation vorhanden)
- [ ] Happy Path durch automatisierten Test abgedeckt (JUnit / Playwright)
- [ ] PR eröffnet, Issue via `Closes #` verknüpft, bereit für ≥ 1 Review-Approval

> Hinweis: Den `--repo`-Wert oben (`dfme/budget-buddy`) ggf. an euer eigenes
> Repo anpassen.
