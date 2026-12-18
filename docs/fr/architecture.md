# Architecture questionnaire (prototype)
```mermaid
sequenceDiagram
participant U as Navigateur
participant Q as QuestionnaireExpert
participant S as SDK Expert
participant W as Moteur HTTP
participant D as Domaine
U->>Q: POST question / réponse
Q->>S: Contrat v1
S->>W: Requête HTTP locale
W->>D: Invariants
W-->>S: Résultat
S-->>Q: Résultat
Q-->>U: JSON
```
Une interface web responsive et un adaptateur HTTP isolé; contenu utilisateur affiché avec textContent, CSP, serveur sur loopback. Langues pilotes FR/EN/ES/PT/DE/IT/AR/ZH/HI/JA/RU; RTL pour arabe. Traductions fonctionnelles initiales à relire par locuteurs. Pas d'authentification ni stockage durable, production interdite. PWA installable, clients natifs, accessibilité et sécurité restent à valider.
