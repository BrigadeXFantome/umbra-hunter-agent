# Audit de renommage — Umbra Hunter

Audit en lecture seule du dépôt `BrigadeXFantome/umbra-hunter-agent`, branche
`main`. Identité confirmée : **Umbra Hunter**, slug `umbra-hunter`, module
Python `umbra_hunter`, préfixe `UMBRA_HUNTER_`. Le choix de données reçu
(`user_state=2`) est interprété comme : **nouvelle racine avec migration
explicite**, sans suppression automatique de l'ancien état. Aucun URL officiel
de documentation n'a été fourni.

Le dépôt n'a pas été modifié. Le comptage ci-dessous est une recherche statique
sur les fichiers suivis ; « occurrence » désigne un match textuel, pas un
fichier ni une déclaration active.

## 1. Cartographie de l'architecture et de la surface visuelle

### Cœur et runtime Python

- Racine : `run_agent.py`, `cli.py`, `model_tools.py`, `toolsets.py`,
  `hermes_bootstrap.py`, `hermes_constants.py` et les modules racine
  `hermes_*.py`; `setup.py`, `pyproject.toml`, `hermes` (launcher), scripts
  d'activation et fichiers d'installation.
- `agent/` : boucle d'agent, appels modèle, mémoire, prompt et exécution.
- `hermes_cli/` : paquet principal de commandes/configuration/services,
  **952 fichiers suivis**; contient `main.py`, configuration, plugins,
  install/update, gestion des profils, skins, bandeau et services.
- `hermes_agent/` : **7 fichiers seulement**, principalement le mécanisme de
  compatibilité de modules déplacés (`compat/finder.py`, `moves.py`,
  `required_names.py`, etc.). Ce n'est pas le paquet du cœur d'agent.
- `hermes_platform/` : résolution des faits de plateforme et exécutables,
  **20 fichiers**.
- Autres composants transverses : `gateway/`, `persistence/` (SQLite),
  `tools/`, `terminal_backends/`, `providers/`, `cron/`, `approval/`,
  `session_rules/`, `speech/`, `browser/`, `bots/`, `acp_adapter/`.
- Extensions et données extensibles : `plugins/`, `plugin-catalog/` (**2 916
  fichiers**), `skills/`, `optional-skills/`, `contributors/`, `evals/`.

### Interfaces et contrats

- `tui_gateway/` (**132 fichiers**) : serveur Python JSON-RPC, contrats
  Pydantic et handlers; le générateur
  `scripts/gen_gateway_contracts.py` produit des contrats TypeScript et
  OpenRPC.
- `ui-tui/` (**680 fichiers**) : interface Ink/TypeScript, bannière, thèmes,
  traduction, build et tests.
- `apps/` (**6 193 fichiers**) : Electron desktop, `apps/shared` (contrats et
  client gateway partagés), bootstrap installer Tauri et outils associés.
- `web/` : web app/dashboard; `website/` (**780 fichiers**) : Docusaurus,
  documents traduits, page produit, marché et déploiement.
- `locales/` : catalogues CLI et TUI (`*.yaml`, `*.tui.yaml`) et clés
  générées; Desktop dispose de nombreux fichiers de locale dans
  `apps/desktop/src/i18n/`.

### Assets et identité visuelle

- Les 10 fichiers de `assets/` comprennent `banner.png`, icônes SVG maîtres,
  fonds et illustrations Nous.
- `website/static/img/` contient favicon, logos clair/sombre et bannière.
- `apps/desktop/src/assets/` et
  `apps/bootstrap-installer/src-tauri/icons/` contiennent les assets Desktop
  et installateur. `scripts/generate-icons.mjs`,
  `scripts/generate_icons.py` et `scripts/ci/check_icons.sh` sont la chaîne
  de génération/vérification.
- CLI : `hermes_cli/banner.py`, `hermes_cli/colors.py`, `hermes_cli/skin_engine.py`.
- TUI : `ui-tui/src/banner.ts`, `ui-tui/src/components/branding.tsx`,
  `ui-tui/src/theme.ts`; contrat de skin et palettes dans
  `apps/shared/src/skin.ts` et `apps/shared/src/theme-presets.ts`.
- Desktop : `apps/desktop/DESIGN.md`, tokens et composants de redesign sous
  `apps/desktop/src/app/redesign/tokens/` et `apps/desktop/src/components/ui/`.

### Packaging, build et déploiement

- Python : `pyproject.toml`, `setup.py`, `uv.lock`; runtime PM séparé dans
  `pm/pyproject.toml`, `pm/uv.lock`, `pm/lock.json`.
- JavaScript : `package.json`, `pnpm-workspace.yaml`, `pnpm-lock.yaml`;
  workspaces `ui-tui`, `ui-tui/packages/umbra-hunter-ink`, `apps/shared`,
  `apps/desktop`, `apps/bootstrap-installer`, `tests-js`, `website` et
  d'autres paquets de plugins.
- Images : `Dockerfile`, `docker-compose.yml`,
  `docker-compose.windows.yml`, `docker/`, workflow Docker.
- Nix : `flake.nix`, `flake.lock`, `nix/packages.nix`, `nix/overlays.nix`,
  modules NixOS/Home Manager, Desktop et checks.
- Installation : `setup-hermes.sh`, `setup-hermes.ps1`,
  `scripts/install.sh`, `scripts/install.ps1`, `scripts/install.cmd`,
  `activate*`, scripts PM.
- CI/CD : **49 workflows** dans `.github/workflows/` (tests Python/JS,
  installateurs, Desktop, Docker, Nix, website, releases et catalogue).

## 2. Inventaire des occurrences et criticité

### Méthode et volume global

Le dépôt contient **29 568 fichiers suivis**. `git grep -I -i -o hermes
-- ':!*.lock'` trouve **213 335 occurrences** textuelles; le même balayage
sans exclusion des lockfiles en trouve 213 354. Une expression ciblant les
noms techniques (`hermes_agent`, `hermes_cli`, `hermes_platform`,
`hermes_constants*`, `hermes-agent`, `umbra-hunter-tui`, `@hermes/*`) trouve
49 980 matches. Ces volumes incluent documentation, tests, données de
catalogue, fixtures et fichiers générés : ils ne représentent pas 213 335
changements de code.

Répartition des occurrences (dossiers de premier niveau, non-lockfiles) :

| Dossier | Matches |
|---|---:|
| `tests/` | 77 010 |
| `apps/` | 26 934 |
| `website/` | 25 287 |
| `hermes_cli/` | 20 710 |
| `plugin-catalog/` | 18 505 |
| `scripts/` | 10 939 |
| `locales/` | 7 387 |
| `agent/` | 3 412 |
| `gateway/` | 2 887 |
| `plugins/` | 2 340 |
| fichiers racine | 2 142 |
| `tools/` | 2 120 |
| `web/` | 1 584 |
| `optional-skills/` | 1 454 |
| `ui-tui/` | 1 251 |
| `tui_gateway/` | 1 143 |
| `skills/` | 1 015 |
| `evals/` | 955 |
| `terminal_backends/` | 901 |
| `nix/` | 881 |
| autres répertoires (cron, .github, Docker, PM, persistence, ACP, etc.) | 4 478 |

### Critique — Code et runtime

- Import statique hors tests : **1 897 lignes** importent les anciens modules
  Python ciblés. Détail des imports directs observés : `hermes_cli` 1 482,
  `hermes_platform` 54, `hermes_agent` 40, `hermes_constants` 254; d'autres
  modules racine (`hermes_logging`, `hermes_scope`, etc.) sont aussi concernés.
- `pyproject.toml` expose `hermes`, `hermes-agent` et `hermes-acp`.
  `[tool.hermes].update-startup-files`, `hermes_bootstrap.py` et le launcher
  `hermes` sont chargés par des chemins spécifiques lors du démarrage et de
  l'auto-update.
- Workspace TS : `umbra-hunter-tui`, `@umbra-hunter/ink`, `@umbra-hunter/shared`, identité
  `hermes`/`Hermes` de Desktop, références `workspace:*`, lockfile,
  builds et sorties Electron.
- `hermes_agent/compat/MOVES` et `REQUIRED_NAMES` sont un registre de chemins
  importables par des versions antérieures et des plugins épinglés; ne pas les
  traiter comme de simples occurrences textuelles.

### Critique — Système et données utilisateur

- `HERMES_HOME` domine avec **10 145** mentions; `HERMES_RUNTIME_DIR` en a
  **335**. Le scan lexical de fichiers sources a trouvé **1 079 formes
  distinctes `HERMES_*`**, chiffre incluant tests, fixtures et générations,
  donc pas un nombre de paramètres réellement lus par le runtime. Les noms
  critiques incluent aussi `HERMES_PROFILE`, `HERMES_DATA_DIR_SUFFIX`,
  `HERMES_TUI_*`, `HERMES_DESKTOP_*`, `HERMES_PYTHON`,
  `HERMES_DISABLE_LAZY_INSTALLS` et variables de gateway/session.
- Racine POSIX actuelle : `~/.hermes`; Windows : `%LOCALAPPDATA%\\hermes`.
  Les contenus comprennent `config.yaml`, `.env`, profils, `logs/`,
  `sessions/`, `memories/`, `skills/`, `skins/`, `plans/`, `workspace/`,
  `cron/`, `tools/`, caches PM et environnements installés.
- Stockage SQLite : `state.db` (par profil), `shared-state.db` et d'autres DB
  fonctionnelles. Les noms des DB ne sont pas tous préfixés Hermes, mais leur
  emplacement, leurs journaux WAL et le code de migration le sont.
- Services : `hermes-gateway`, service de plugin
  `hermes-kanban-dispatcher`, unités systemd/LaunchAgent et chemins
  d'installation. `hermes://` est un deep link enregistré par l'application;
  `hermes-gateway-v1` est un identifiant de protocole partagé par clients et
  serveur.
- Desktop possède une identité dérivée centralement par
  `apps/desktop/product-identity.cjs` (display name, appId, channel, userData,
  protocole et identité MSIX), et des clés de persistance front-end.

### Moyen — Infrastructure, CI/CD et tests

- 49 workflows; 30 fichiers Docker associés; 17 manifestes `pyproject.toml`,
  `package.json`, workspace pnpm ou flake selon le comptage de ces types.
- `tests/` compte 9 763 fichiers suivis; `tests-js/` 67. Beaucoup de matches
  sont des attentes de compatibilité, fixtures, contrats ou copies de docs.
  `tests/compat/old_updater_surface.json` est un contrat historique, pas une
  liste à réécrire aveuglément.
- Nix expose package, overlays, NixOS/Home Manager et dérivations Desktop;
  Docker et installateurs publient des noms d'image/produit; tests CI
  déterminent leurs sélecteurs depuis les chemins modifiés.

### Faible — Cosmétique et docs

- READMEs `README.md`, `README.es.md`, `README.zh-CN.md`,
  `README.ur-pk.md`; plus les docs utilisateur et développeur sous
  `website/docs/` et leur copie chinoise sous `website/i18n/zh-Hans/`.
- Bannières CLI et TUI, palettes et skins, logos, favicon, noms affichés,
  textes localisés. La bannière inclut le logo Hermes/Caduceus; le TUI affiche
  également « Nous Research » en bas de certains écrans.
- Les docs de variables d'environnement, installation, mise à jour, profils,
  Docker, Nix, plugins, Desktop et CLI doivent être cohérentes avec le nouveau
  nom et la politique de migration.

## 3. Matrice des risques et pièges

| Surface | Rupture possible | Garde-fou |
|---|---|---|
| Graphe Python | Imports circulaires, identité de classes dupliquée si l'ancien et le nouveau nom chargent deux modules distincts, chemins codés en dur dans subprocess/`-m`/scripts. | Déplacer par sous-systèmes, garder l'ancien et le nouveau nom comme **un seul objet module** via l'infrastructure de compatibilité, tester imports froids et chemins `python -m`; rechercher imports tardifs, `importlib`, `runpy`, scripts et chemins d'update. |
| Compatibilité updater | Un ancien updater exécute `hermes_bootstrap.py`, `hermes_constants.py` ou `hermes_cli.main` après échange du checkout. | Mettre à jour `MOVES`, `REQUIRED_NAMES`, le générateur `scripts/move/generate_shims.py`, la liste `update-startup-files` et tests historiques ensemble. Ne supprimer un shim qu'après échéance supportée documentée. |
| Plugins/skills | Plugins catalogués et plugins pip importent certains vieux modules; PM traite `hermes-agent[...]` comme la dépendance locale du produit. Découverte dynamique, manifests plugin et commandes de skills peuvent casser sans erreur de typecheck. | Conserver compatibilité des imports/API publiée dans `hermes_cli/data/plugin_api.json`, mettre à jour les noms de dépendance et test de chargement réel; ne pas renommer les noms/URLs des plugins externes sans preuve d'appartenance au produit. |
| Python ↔ TUI ↔ Desktop/web | `tui_gateway/contracts` génère TypeScript/OpenRPC; le protocole websocket `hermes-gateway-v1` et le client partagé sont consommés par Ink, Desktop et dashboard. Des versions mixtes peuvent ne plus négocier la connexion. | Décider si le nom du protocole wire reste stable (recommandé pendant la transition) ou est versionné; changer modèles → générateur → sorties générées dans le même lot; couvrir clients anciens et nouveaux. |
| Fichiers de configuration | Basculer le home par défaut peut faire croire à un premier lancement et masquer config, secrets, profils et sessions; écrire dans une mauvaise home est perte de données. | Choix reçu : nouvelle racine avec migration explicite. Introduire `UMBRA_HUNTER_HOME`, accepter temporairement `HERMES_HOME` avec priorité documentée, commande de migration dry-run/backup/verify, source conservée et aucun effacement automatique. Migration SQLite par snapshot cohérent (WAL), préserver modes/perms, symlinks et `.env`. |
| Desktop | Changer `appId`, userData ou schéma deep-link séparément peut créer une seconde app, casser les mises à jour, isoler les sessions ou remplacer le gestionnaire OS. | Garder `product-identity.cjs` comme source unique; définir migration de userData et double gestion du deep-link avant de publier le nouvel identifiant; tests de canaux stable/canary/store. |
| Infra/docs | Changer les URLs vers une destination supposée brise installateurs, updater, badges, docs, feed, issues, catalogues et liens de récupération. | Aucun nouveau domaine n'a été fourni : maintenir les URLs upstream explicites ou remplacer seulement par le dépôt connu `BrigadeXFantome/umbra-hunter-agent`; laisser les URLs publiques de docs en attente d'une destination confirmée. |

**Faux positifs à conserver ou examiner manuellement :**

- URLs vers Nous Research, fournisseurs, APIs, paquets tiers, GitHub upstream,
  Discord, modèles et sources de plugins : un changement de marque ne change
  pas l'ownership ni les destinations nécessaires.
- `LICENSE` est MIT avec `Copyright (c) 2025 Nous Research`. La licence et les
  avis de copyright doivent rester présents conformément à MIT. Une licence
  logicielle n'accorde pas automatiquement le droit de réutiliser les marques,
  illustrations et assets Nous; remplacer les logos uniquement par des assets
  créés ou autorisés.
- Noms d'API/contrat historiques, exemples de configuration, données de test,
  corpus d'évaluation et noms d'autres produits : garder s'ils sont des entrées
  externes ou des invariants de compatibilité.

**Codespace observé (lecture seule) :** branche `main` propre; `.venv`, `venv`,
`node_modules`, `ui-tui/node_modules`, `apps/desktop/node_modules` et
`website/node_modules` absents du checkout; aucun `hermes` sur le `PATH`.
Il n'y a donc pas d'installation editable visible dans ce dépôt à invalider.
`source ./activate` est le workflow développeur supporté et PM possède les
environnements; ne pas lancer `pip install -e .`/`uv` brut ni effacer des
caches partagés. Une installation éditable existante garde ses pointeurs de
fichiers/modules et doit être resynchronisée après les moves. `pnpm-lock.yaml`
et symlinks workspace doivent être recalculés après renommer des paquets; le
store de paquets peut être conservé. Ne pas déplacer l'état réel du home
Codespace dans le cadre du refactoring.

## 4. Plan séquentiel sans régression

Chaque lot ci-dessous est un commit autonome. Les commandes sont des
propositions pour une exécution ultérieure; **elles n'ont pas été lancées**.

### Lot 0 — Baseline reproductible

Établir l'état de référence et les tests par contrat avant toute modification.

```bash
git status --short
export HERMES_HOME="$(mktemp -d)"
export HERMES_RUNTIME_DIR="$(mktemp -d)"
just setup
just js-install
source ./activate
just check
scripts/run_tests.sh tests/hermes_cli/test_profiles.py tests/hermes_cli/test_backup.py
scripts/run_tests.sh tests/e2e/core/upgrade/test_update_userstate_import.py tests/e2e/core/upgrade/test_update_userstate_realistic.py
pnpm --dir ui-tui run check
pnpm --dir apps/desktop run check
pnpm --dir website run build:fast
```

Commit : `test: capture identity and upgrade compatibility baseline`.
`just setup`/`just js-install` sont omis tant que l'utilisateur n'autorise pas
l'implémentation. `just check` est le contrôle global Python/CI du dépôt;
`scripts/run_tests.sh` est le runner Python canonique, pas `pytest` direct.

### Lot 1 — Alias env et migration explicite des données

Introduire le nouveau résolveur de home et une commande de migration sans
encore déplacer les paquets. Comportement recommandé : `UMBRA_HUNTER_HOME`
explicite; `HERMES_HOME` legacy accepté pendant transition; aucun déménagement
au premier lancement. La commande proposée
`umbra-hunter migrate-home --dry-run` produit une prévisualisation; exécution
réelle fait sauvegarde, copie atomique/vérifiée et conserve l'ancien arbre.
Racine cible proposée : `~/.umbra-hunter` (POSIX) et
`%LOCALAPPDATA%\\UmbraHunter` (Windows), à confirmer avant merge.

Fichiers centraux : `hermes_constants.py`, `hermes_cli/config_home.py`,
`hermes_cli/profiles.py`, backup/restore SQLite, installateur et documentation
de variables. Ajouter tests de migration/config/profils, interruption/reprise,
permissions, home personnalisé, DB avec WAL et home déjà migré.

```bash
scripts/run_tests.sh tests/hermes_cli/test_profiles.py tests/hermes_cli/test_backup.py
scripts/run_tests.sh tests/e2e/core/upgrade/test_update_userstate_import.py tests/e2e/core/upgrade/test_update_userstate_realistic.py
just check
```

Commit : `feat: add explicit legacy-home migration`.

### Lot 2 — Paquets/imports Python et shims legacy

Faire les moves et mises à jour d'import en une seule frontière vérifiable;
la compatibilité de vieux noms est livrée dans le même commit. Esquisse des
moves principaux :

```bash
git mv hermes_cli umbra_hunter
git mv hermes_platform umbra_hunter_platform
git mv hermes_agent/compat umbra_hunter/compat
git mv tests/hermes_cli tests/umbra_hunter
```

Renommer ensuite les modules racine actifs (`hermes_bootstrap.py`,
`hermes_constants.py`, `hermes_dir_acl.py`, `hermes_logging.py`,
`hermes_scope.py`, `hermes_startup_watchdog.py`, `hermes_state.py`,
`hermes_state_common.py`, `hermes_state_loop_guard.py`,
`hermes_state_registry.py`, `hermes_time.py`, `hermes_yaml.py`) vers leurs
équivalents `umbra_hunter_*.py`. Conserver `hermes_agent` et les anciens
chemins comme shims si des versions/installations/plugins les atteignent.
Les fichiers `hermes_constants_scratch*.py` sont à inventorier comme outils
non-production avant décision, pas à réécrire automatiquement.

Mettre à jour imports, `setup.py`/`pyproject.toml`, lanceurs,
`update-startup-files`, détection de chemins, `hermes_agent/compat/MOVES`,
`REQUIRED_NAMES`, génération de shims et tests de compat. Générer les shims
avec l'outil existant après mise à jour de la matrice, jamais à la main.

```bash
hermes pm lock
source ./activate
scripts/run_tests.sh tests/umbra_hunter/ tests/tui_gateway/ tests/agent/
python -c 'import umbra_hunter; import umbra_hunter_platform'
just check
```

Commit : `refactor: rename Python packages with legacy import aliases`.

### Lot 3 — Distribution Python, commandes CLI et PM

Renommer nom projet, références d'extras auto-dépendantes, scripts d'entrée,
PM identity, messages, détection de processus et chemins d'installation.
Exposer `umbra-hunter`, `umbra-hunter-agent`, `umbra-hunter-acp`; garder
`hermes*` comme alias pendant la période de compatibilité définie. Mettre à
jour `uv.lock` via `hermes pm lock`, puis réactiver l'environnement avec
`source ./activate` (méthode editable supportée; pas d'installation pip brute).

```bash
hermes pm lock
source ./activate
scripts/run_tests.sh tests/umbra_hunter/ tests/acp_adapter/ tests/install/
umbra-hunter --help
hermes --help
just check
```

Commit : `feat: publish Umbra Hunter Python entrypoints`.

### Lot 4 — TUI, packages JS et contrat RPC

Renommer `umbra-hunter-tui`, `@umbra-hunter/ink`, `@umbra-hunter/shared`, workspace imports,
identifiants de paquets; décider explicitement de garder
`hermes-gateway-v1` comme protocole wire stable durant la transition. Tout
changement de contrats passe de `tui_gateway/contracts/` au générateur, puis
aux fichiers générés `apps/shared/src/gateway-contract.generated.ts` et
`gateway-contract.openrpc.json`.

```bash
just js-install
python scripts/gen_gateway_contracts.py
scripts/run_tests.sh tests/tui_gateway/
pnpm --dir ui-tui run check
pnpm --dir apps/shared run check
just test-js
```

Commit : `refactor: rename TUI workspaces and keep gateway wire compatible`.

### Lot 5 — Desktop, protocole OS et installateurs

Mettre à jour le nom affiché, `apps/desktop/product-identity.cjs`, appId,
userData, identifiants MSIX/Tauri, deep-links et noms de bundle. Inclure un
plan de transition pour anciennes données userData et conserver le handler
`hermes://` si nécessaire; ne pas publier avant tests de mise à jour et de
double installation.

```bash
pnpm --dir apps/desktop run check
pnpm --dir apps/desktop run test:desktop:platforms
pnpm --dir apps/desktop run test:desktop:all
scripts/run_tests.sh tests/hermes_cli/test_install_identity.py tests/desktop/
```

Commit : `feat: rebrand desktop and installer identity`.

### Lot 6 — Déploiement, CI et auto-update

Mettre à jour image Docker/tag, Nix `pname`/outputs/overlays/modules, unités
systemd/LaunchAgent, workflow names, caches CI, scripts d'install Windows,
Linux et Termux, release feeds et chemins PM. Garder les références upstream
externes qui ne sont pas des URL de produit. N'ajouter les nouvelles URLs
publiques qu'après fourniture des destinations officielles.

```bash
just lint-docker
just check-nix
scripts/run_tests.sh tests/docker/ tests/ci/ tests/install/
scripts/run_tests.sh tests/e2e/core/upgrade/ tests/e2e/core/windows_update/
just check
```

Commit : `build: publish renamed package and deployment artifacts`.

### Lot 7 — Identité visuelle et docs

Remplacer les assets autorisés, bannière CLI/TUI, thème, README multilingues,
site et locales; corriger docs et liens internes. `scripts/generate-icons.mjs`
génère les dérivés; ne pas modifier directement les artefacts générés.

```bash
just check-icons
pnpm --dir ui-tui run check
pnpm --dir apps/desktop run check
just docs-check
just docs-build
```

Commit : `docs: apply Umbra Hunter identity and visual assets`.

### Lot 8 — Retrait différé des compatibilités

Après la fenêtre de compatibilité décidée et vérifiée : retirer les anciens
alias/shims, contrats obsolètes et noms d'installation uniquement si aucun
updater supporté, plugin catalogué ou client Desktop ne les utilise encore.
Rejouer les contrats d'upgrade depuis un ancien checkout réel et la suite
complète.

```bash
just check
just test-all
just test-js
just check-nix
just lint-docker
```

Commit : `chore: retire legacy Hermes aliases after compatibility window`.

## 5. Refonte visuelle ciblée

Éditer seulement les surfaces d'identité (pas la logique métier) :

- **Nom/version et CLI :** `hermes_cli/banner.py` (logo ASCII, texte/version,
  lien de release), `hermes_cli/colors.py`, contenu/skin dans
  `hermes_cli/skin_engine.py`, textes `locales/*.yaml`.
- **TUI :** `ui-tui/src/banner.ts` (dessins et gradients),
  `ui-tui/src/components/branding.tsx` (taglines et labels),
  `ui-tui/src/theme.ts` (nom/couleurs par défaut),
  `apps/shared/src/theme-presets.ts`, `apps/shared/src/skin.ts`,
  `locales/*.tui.yaml`, puis vérification des snapshots/contrats visuels.
- **Desktop/installateur :** `apps/desktop/product-identity.cjs`,
  `apps/desktop/package.json`, `apps/desktop/electron-builder.config.cjs`,
  `apps/bootstrap-installer/src-tauri/tauri.conf.json`,
  `apps/desktop/src/assets/`,
  `apps/bootstrap-installer/src-tauri/icons/`; générer avec
  `scripts/generate-icons.mjs` et vérifier avec `just check-icons`.
- **Site :** `website/docusaurus.config.ts`,
  `website/src/css/custom.css`, `website/static/img/` (logos, favicon, bannière),
  README site et liens. Domaine de production à fournir avant remplacement.
- **README et docs :** `README.md`, `README.es.md`, `README.zh-CN.md`,
  `README.ur-pk.md`; docs `website/docs/`, traduction miroir
  `website/i18n/zh-Hans/`, instructions d'installation et configuration.
- **Locales UI :** `apps/desktop/src/i18n/` et les catalogues CLI/TUI ci-dessus.
  Conserver les clés structurées et utiliser les vérifications de clés
  existantes plutôt qu'un remplacement massif.

Ordre visuel recommandé : texte de marque → source d'assets → génération
dérivée → locales et documents → build visuel et vérification des liens.
Ne pas retoucher les palettes produit complètes si le seul objectif est de
changer le nom; la refonte de couleurs est un choix de design distinct.

## Notes

1. Aucun build, test ou lancement applicatif n'a été fait : l'instruction est
   un audit sans modification et les dépendances ne sont pas installées dans
   le checkout observé.
2. Le domaine de documentation, l'ownership des illustrations/logos Nous et
   la durée de compatibilité des commandes, variables, chemins et protocoles
   historiques restent à fixer avant les lots de publication.
3. La migration choisie est **explicite et réversible** : conserver les données
   sources, produire un rapport de migration vérifiable et ne pas supprimer
   l'ancien home automatiquement.
