# Démonstration portable — installation multiplateforme

**Prototype local non signé et non destiné à la production.** Sélectionner l'artefact GitHub Actions qui correspond à votre système et architecture : Windows x64/arm64, Linux x64/arm64 ou macOS x64/arm64. Les bibliothèques domaine et SDK sont intégrées par compilation, elles ne nécessitent pas de second installeur. Les six packages autonomes sont générés par la CI, mais leur exécution native par architecture et leur signature restent à valider.

1. Télécharger l'artefact depuis l'exécution CI vérifiée; extraire le ZIP extérieur GitHub Actions dans un répertoire temporaire privé.
2. Vérifier la provenance du ZIP intérieur et de l'installateur, par exemple depuis le téléchargement authentifié de l'exécution GitHub exacte; une somme SHA-256 seule ne prouve pas l'authenticité d'une release. Le fichier .sha256 fournit un contrôle d'intégrité.
3. En Python 3.11+, exécuter `python install.py --archive expert-demo-linux-x64.zip --destination /chemin/prive/expert-demo --rid linux-x64 --sha256 <digest-verifie>`. Adapter le RID, le chemin et le digest. La destination doit être nouvelle, dans un répertoire parent utilisateur existant. L'installeur refuse les archives malveillantes et ne lance pas les exécutables.
4. Dans deux terminaux, entrer dans les sous-dossiers server et questionnaire. Sous Linux/macOS, exécuter respectivement `ASPNETCORE_ENVIRONMENT=Development ./Expert.Server` et `ASPNETCORE_ENVIRONMENT=Development ./Expert.Questionnaire`. Sous Windows PowerShell, définir `$env:ASPNETCORE_ENVIRONMENT = 'Development'` puis lancer `.\Expert.Server.exe` ou `.\Expert.Questionnaire.exe` dans le dossier correspondant.
5. Ouvrir http://127.0.0.1:5081. Arrêter les deux processus avec Ctrl+C. Supprimer le dossier installé pour désinstaller. Le moteur ne conserve pas les données.

Ne jamais exposer en réseau, utiliser de données personnelles ou contourner les contrôles du système. La signature, l'authentification, les tests natifs, le packaging MSIX/AAB/Apple/Flatpak et les politiques de stores font partie des jalons de production; aucune publication store n'a lieu dans cette CI.
