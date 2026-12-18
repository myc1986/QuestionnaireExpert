# Expert — Feuille de route QuestionnaireExpert
**Base auditée : Prod; contrôle de Dev effectué sur l'arborescence.** Le dépôt contient des services WCF/ASMX de gestion des questions/réponses, pas de client natif complet. Cible proposée : couche d'expérience utilisateur et adaptateur de compatibilité.
## Audit statique
- P0 : projet .NET Framework 4.5.1 avec ProjectReference externe vers QuestionnaireWebExpert.Web et types QuestionnaireWebExpert.Classes non présents dans les trois arborescences. Compilation autonome non démontrée.
- P0 : divergence entre la gestion WCF et ASMX : normalisation des clés non uniforme; lecture WCF des questions traitées seulement. État de dictionnaires statiques/locaux, risque de perte au redémarrage et concurrence; initialisation et entrée null à traiter.
- P0 : rendu HTML par concaténation de données utilisateur; surfaces d'administration et configuration à auditer et durcir; ne pas exploiter ni publier de détails sensibles.
- P1 : URI de développement codées en dur, réponse HTML mal formée; doublons de logique; service exemple Service1 à isoler après validation des usages.
## Architecture proposée
Client web/PWA puis MAUI si preuve de faisabilité; modèle de présentation, cas d'usage client, port IExpertApi et adaptateur SDK du dépôt API. Stockage durable côté moteur WCF modernisé; aucun dictionnaire global métier. Compatibilité SOAP uniquement si nécessaire.
## Lots
1. Q0 — Dépendance et co-conception. Retrouver projet externe ou documenter son indisponibilité, cartographier Q/R, maquettes et parcours accessibles. Preuve : contrats anciens et liste de comportements validés.
2. Q1 — Reproduire défauts de gestion Q/R par tests de caractérisation (clé, null, question non répondue, duplicate, réponse inconnue). Créer solution SDK .NET 11 et tests en CI. Dépend Q0; tests rouges puis verts, compilation trois OS.
3. Q2 — Isoler modèle/ports; remplacer état mutable local par appels au SDK API v1. Dépend Q1/G2/A2. Preuve : tests de contrat, erreur réseau/timeout, aucune perte après redémarrage.
4. Q3 — Parcours complet question/réponse côté client, validation, rendu sûr, accessibilité clavier et lecteurs d'écran. Dépend Q2/G3. Preuve : Playwright, tests sur écran mobile/desktop.
5. Q4 — Plateformes et langues : PWA, preuve MAUI sur cibles supportées, Linux PWA ou adaptateur, tests appareils; i18n avec français/anglais pilotes. Dépend Q3. Preuve : matrice de builds signés/testés, politiques stores.
6. Q5 — DAST, MASVS, performance client, builds reproductibles / signatures, distribution staging et rollback. Dépend G5 et Q4; aucune publication réelle sans validation.
## Règles communes (Definition of Done)
- Co-conception : atelier métier et UX, parcours et règles métier documentés, maquettes accessibles testées avec utilisateurs, validation des critères avant développement. ADR versionné pour toute décision structurante.
- Agile : sprints de deux semaines proposés, backlog priorisé P0 (blocage/sécurité), P1 (fonctionnalité), P2 (optimisation), démo et rétro. Aucune durée de livraison garantie avant estimation.
- PDCA par anomalie : Plan (reproduire, impact, hypothèse, test rouge), Do (correctif minimal), Check (tests verts, preuve CI, métriques), Act (refactor, prévention, documentation).
- Clean Architecture : Domain sans dépendance d'infrastructure; Application dépend du domaine; Infrastructure et Présentation implémentent les ports; composition à la racine. SOLID, DRY sans abstraction prématurée. Revue obligatoire.
- .NET 11 stable, SDK 11.0.101, runtime 11.0.1 au 17/12/2026; global.json sans préversion, correctifs mensuels, réévaluation du support. Référence : https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core.
- CI par PR et push : restore verrouillé, format/analyseurs, build warnings-as-errors, tests unitaires/intégration/contrat, couverture (cible initiale 80% lignes métier nouvelles, revue des cas critiques), SAST, SCA, secrets, SBOM, artefacts immuables; pas de fusion si échec. TDD red-green-refactor et preuve du test de régression.
- CD : build reproductible, signature/provenance, staging isolé, smoke tests, validation humaine production, déploiement progressif et rollback vérifié. Aucun déploiement réel ni publication store avant autorisation et comptes/signatures disponibles.
- Sécurité : modèle de menace STRIDE et registre des risques, moindre privilège, authentification/autorisation à définir en co-conception, données minimisées, audit sans données sensibles, TLS, validation/encodage, secrets hors Git, remédiation des dépendances, audit indépendant. Pas de conformité certifiée implicite. Ne pas publier de détails de secrets ou de reproduction d'exploits dans les issues publiques.
- Scalabilité verticale : profilage, CPU/mémoire, index, quotas. Horizontale : processus web sans état, données durables partagées, réplicas + équilibrage, tests de concurrence, limites et timeouts; objectifs p95, débit et disponibilité à fixer avec le métier.
- Chaque lot ci-dessous doit être découpé en PR courtes, vérifié par CI et accepté après démonstration.
## Coordination
Global (proposé) : https://github.com/myc1986/APIWebServiceSystemExpertCSharp/blob/expert/roadmap-modernisation/tasks/roadmap-global.md

## Actualisation 18/12/2026
Q1/Q2 et parcours Q3 : intégration validée en démonstration Windows/macOS/Linux, persistance, origine IA, demande de réexamen humain et secours automatique. Onze langues UI disponibles; archives autonomes x64/ARM64 générées. Tests navigateur réels, accessibilité, comptes authentifiés, clients mobiles et signatures restent ouverts; pas de déploiement production.
