# Start her – Windows og GitHub

1. Pakk ut ZIP-filen på skrivebordet.
2. Åpne mappen DocuMind og dobbeltklikk på run-windows.cmd.
3. Vent til installasjonen og serveren er ferdig. Hold kommandovinduet åpent.
4. Åpne http://localhost:5098. Velg Manager eller Analyst.
5. Prøv spørsmål: «Når skal statusrapport sendes?» eller «What is the deadline for expense claims?»

## GitHub

Opprett et nytt tomt repository med navnet **DocuMind-AI-Document-Management** på https://github.com/new. Velg Public bare dersom du har kontrollert at du ikke har sensitiv informasjon. Ikke opprett ekstra README eller .gitignore på GitHub.

Åpne selve DocuMind-mappen i Filutforsker; skriv cmd i adressefeltet og trykk Enter. Kontroller at kommandoen dir viser README.md, client og server. Ikke kjør git init på C:\.

```cmd
git init
git add .
git status
git commit -m "Initial DocuMind document intelligence project"
git branch -M main
git remote add origin https://github.com/muneer273/DocuMind-AI-Document-Management.git
git push -u origin main
```

Bytt URL hvis du bruker et annet repository-navn. Kontroller at .venv, data, databaser, miljøfiler og node_modules ikke blir lagt til. Se README for hvordan en arbeidsgiver kan kjøre prosjektet. GitHub er kildekodelager, ikke en aktiv demo. Docker-konfigurasjonen er laget for en separat offentlig demo med fiktive, skrivebeskyttede dokumenter.
