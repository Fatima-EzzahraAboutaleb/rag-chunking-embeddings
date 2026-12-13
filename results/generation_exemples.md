# Réponses générées (Exercice 8)

LLM : `qwen2.5:3b` via Ollama, température 0, Top-3. ✓ = chunk contenant un passage de référence. Fichier généré par `src/generation.py`.


## Q01 (definition) — Qu'est-ce que la télémédecine ?

**Réponse attendue :** Une pratique médicale à distance utilisant les télécommunications et les technologies de l'information et de la communication.


**rag_E11** (5.14 s, 75 mots)
- [1] ✓ 02_telemedecine.txt § Introduction
- [2] ✗ 02_telemedecine.txt § Définition
- [3] ✓ 02_telemedecine.txt § Définition

> La télémédecine regroupe les pratiques médicales rendues possibles par les télécommunications et les technologies numériques, permettant des prestations de santé à distance et l'échange d'information médicale. Elle fait partie de la télésanté, qui englobe également des activités de promotion de la santé et de recherche appliquée à la santé. Selon l'Organisation mondiale de la santé, la télémédecine est une forme de pratique médicale à distance utilisant les technologies de l'information et de la communication. [3]


**rag_E10** (4.91 s, 76 mots)
- [1] ✗ 02_telemedecine.txt § Principes directeurs et prescriptions
- [2] ✓ 02_telemedecine.txt § Introduction
- [3] ✗ 02_telemedecine.txt § Définition

> La télémédecine est une pratique de la médecine qui utilise les télécommunications et les technologies numériques pour rendre les prestations de santé à distance possibles et facilitées. Elle fait partie de concepts plus larges comme la télésanté ou l'e-santé. La télésanté englobe des activités, des services et des systèmes liés à la santé pratiqués à distance, utilisant les TIC pour répondre aux besoins de promotion de la santé, de soins et de gestion de la santé.


**sans_contexte** (2.83 s, 18 mots)

> La télémédecine est une pratique où les soins médicaux sont fournis à distance, via des technologies de communication.


## Q02 (definition) — Que désigne le terme mHealth ?

**Réponse attendue :** La santé mobile : la pratique de la médecine et de la santé publique à l'aide d'appareils mobiles.


**rag_E11** (3.32 s, 25 mots)
- [1] ✓ 11_mhealth.txt § Introduction
- [2] ✗ 02_telemedecine.txt § M-health
- [3] ✗ 11_mhealth.txt § Introduction

> Le terme mHealth désigne l'usage des technologies de l'information et de la communication, notamment les smartphones et tablettes, pour les services et informations de santé.


**rag_E10** (3.58 s, 31 mots)
- [1] ✓ 11_mhealth.txt § Introduction
- [2] ✗ 11_mhealth.txt § Introduction
- [3] ✗ 02_telemedecine.txt § M-health

> Le terme mHealth désigne la pratique de la médecine et de la santé publique à l'aide d'appareils mobiles, comme les téléphones mobiles, les tablettes électroniques et les assistants numériques personnels. [1]


**sans_contexte** (2.72 s, 18 mots)

> Le mHealth fait référence aux applications de santé et de soins de santé utilisées sur des appareils mobiles.


## Q03 (definition) — Qu'est-ce que le quantified self ?

**Réponse attendue :** Une pratique (automesure connectée) regroupant outils, principes et méthodes permettant à chacun de mesurer, analyser et partager ses données personnelles.


**rag_E11** (13.28 s, 53 mots)
- [1] ✓ 12_quantified_self.txt § Introduction
- [2] ✗ 12_quantified_self.txt § Nom et traduction
- [3] ✗ 12_quantified_self.txt § Le quantified self et les données personnelles

> Le quantified self, aussi appelé automesure connectée, quantification de soi, mesure de soi ou personal analytics, est une pratique qui utilise des outils, des principes et des méthodes pour mesurer, analyser et partager les données personnelles de chacun. Les outils peuvent être des objets connectés, des applications mobiles ou des applications Web. [1]


**rag_E10** (4.68 s, 64 mots)
- [1] ✗ 12_quantified_self.txt § Historique
- [2] ✓ 12_quantified_self.txt § Introduction
- [3] ✗ 12_quantified_self.txt § Le quantified self et les données personnelles

> Le quantified self, aussi appelé automesure connectée, quantification de soi, mesure de soi ou personal analytics, est une pratique née aux États-Unis qui regroupe les outils, les principes et les méthodes permettant à chacun de mesurer ses données personnelles, de les analyser et de les partager. Les outils du quantified self peuvent être des objets connectés, des applications mobiles ou des applications Web. [2]


**sans_contexte** (3.03 s, 25 mots)

> Le quantified self est une pratique qui consiste à recueillir et à analyser des données sur soi-même, généralement via des objets connectés ou des applications.


## Q04 (definition) — Qu'est-ce que FHIR ?

**Réponse attendue :** Fast Healthcare Interoperability Resources : un standard décrivant des formats de données (ressources) et une API pour l'échange d'informations médicales.


**rag_E11** (3.59 s, 40 mots)
- [1] ✓ 16_fast_healthcare_interoperability_resources.txt § Introduction
- [2] ✗ 16_fast_healthcare_interoperability_resources.txt § Architecture
- [3] ✗ 16_fast_healthcare_interoperability_resources.txt § Description

> FHIR est un standard décrivant des formats de données et des éléments (appelés « Ressource ») ainsi qu'une interface de programmation applicative (API) pour les échanges des informations médicales. Il a été développé par Health Level Seven International (HL7). [1]


**rag_E10** (4.64 s, 68 mots)
- [1] ✗ 16_fast_healthcare_interoperability_resources.txt § Architecture
- [2] ✗ 16_fast_healthcare_interoperability_resources.txt § Écosystème
- [3] ✗ 16_fast_healthcare_interoperability_resources.txt § Implications pour l'informatique médicale

> FHIR est un standard de données de santé qui est organisé autour de Ressources, comme patient et observation. Chaque Ressource peut être spécifique et spécifiée dans les profils FHIR. Il est utilisé par de nombreux acteurs spécialisés dans les données de santé, comme Apple et des hôpitaux renommés. Il permet l'accès aux données de santé via des API et facilite l'analyse et l'agrégation en temps réel des données.


**sans_contexte** (3.19 s, 31 mots)

> FHIR est une abréviation pour Fast Healthcare Interoperability Resources. Il est un standard de données de santé numérique conçu pour être plus rapide et plus flexible que son prédécesseur, HL7 v2.


## Q05 (definition) — Qu'est-ce qu'un robot médical ?

**Réponse attendue :** Un système robotique utilisé pour une application thérapeutique (chirurgie robotique, réhabilitation neuromotrice).


**rag_E11** (3.79 s, 38 mots)
- [1] ✓ 13_robot_medical.txt § Introduction
- [2] ✗ 13_robot_medical.txt § Les robots médicaux en usages
- [3] ✗ 13_robot_medical.txt § Robots Médicaux

> Un robot médical est un système robotique utilisé dans le cadre d'une application thérapeutique, par exemple lors d'une chirurgie (chirurgie robotique) ou au cours d'un programme de réhabilitation neuromotrice. Il fait partie du domaine de la cobotique. [1]


**rag_E10** (4.44 s, 59 mots)
- [1] ✗ 13_robot_medical.txt § Limitations
- [2] ✗ 13_robot_medical.txt § Les robots médicaux en usages
- [3] ✓ 13_robot_medical.txt § Introduction

> Un robot médical est un système robotique utilisé dans le cadre d'une application thérapeutique, par exemple lors d'une chirurgie (chirurgie robotique) ou au cours d'un programme de réhabilitation neuromotrice. Il fait partie du domaine de la cobotique. Du fait des contraintes importantes en matière de sécurité, ce type de robot est en général doté d'un faible niveau d'autonomie. [3]


**sans_contexte** (2.97 s, 25 mots)

> Un robot médical est un système automatisé conçu pour aider à la prise de décision dans des domaines médicaux, comme la radiologie ou la chirurgie.


## Q06 (mecanisme) — Comment fonctionne l'imagerie par résonance magnétique ?

**Réponse attendue :** Elle utilise l'effet d'un champ magnétique intense sur le spin des protons ; procédé tomographique donnant des coupes virtuelles selon trois plans.


**rag_E11** (4.33 s, 44 mots)
- [1] ✓ 14_imagerie_medicale.txt § Différentes techniques > Champs magnétiques
- [2] ✗ 14_imagerie_medicale.txt § Introduction
- [3] ✗ 14_imagerie_medicale.txt § Différentes techniques > Champs magnétiques

> L'imagerie par résonance magnétique (IRM) fonctionne en utilisant l'effet d'un champ magnétique intense sur le spin des protons. C'est un procédé tomographique qui permet d'obtenir des « coupes virtuelles » du corps suivant trois plans de l'espace (coupe sagittale, coupe coronale et coupe axiale).


**rag_E10** (3.99 s, 39 mots)
- [1] ✓ 14_imagerie_medicale.txt § Différentes techniques > Champs magnétiques
- [2] ✗ 14_imagerie_medicale.txt § Différentes techniques > Champs magnétiques
- [3] ✗ 14_imagerie_medicale.txt § Différentes techniques

> L'imagerie par résonance magnétique (IRM) fonctionne en utilisant l'effet d'un champ magnétique intense sur le spin des protons, permettant d'obtenir des « coupes virtuelles » du corps suivant trois plans de l'espace (coupe sagittale, coupe coronale et coupe axiale).


**sans_contexte** (3.93 s, 50 mots)

> L'imagerie par résonance magnétique utilise un champ magnétique fort et des ondes radio pour produire des images en détail de l'intérieur du corps. Les protéines et les molécules d'eau dans le corps absorbent et réémettent ces ondes. Les données collectées sont ensuite traitées par ordinateur pour former des images tridimensionnelles.


## Q07 (mecanisme) — Comment se déroule la procédure de certification d'un hébergeur de données de santé ?

**Réponse attendue :** Dépôt du dossier auprès d'un organisme accrédité (COFRAC), puis double audit : documentaire puis sur site ; trois mois pour corriger les non-conformités.


**rag_E11** (5.54 s, 80 mots)
- [1] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Introduction
- [2] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Historique
- [3] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Texte de loi

> La certification d'un hébergeur de données de santé est obligatoire et se déroule en trois ans, avec un audit de surveillance chaque année. Elle est délivrée par l'ASIP-Santé, qui a été remplacée par la certification HDS depuis le 1er avril 2018. Depuis 2018, plus de 200 hébergeurs ont été certifiés. Une deuxième version du référentiel est sortie en avril 2024, alignant davantage les exigences sur la norme ISO 27001 et exigeant que les données soient stockées dans l'Espace Economique Européen.


**rag_E10** (3.42 s, 33 mots)
- [1] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Introduction
- [2] ✗ 04_mon_espace_sante.txt § Protection des données > Hébergement des données
- [3] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Exceptions

> La certification d'un hébergeur de données de santé en France est obligatoire et se déroule avec un certificat délivré pour une durée de 3 ans, suivi chaque année d'un audit de surveillance. [1]


**sans_contexte** (4.15 s, 55 mots)

> La certification d'un hébergeur de données de santé implique généralement une évaluation rigoureuse de la conformité aux réglementations en vigueur. Les organismes de certification examinent notamment la sécurité des données, la confidentialité, et la conformité avec les réglementations comme la RGPD. Les hébergeurs doivent fournir des preuves de leur capacité à protéger les données sensibles.


## Q08 (mecanisme) — Comment l'accès du patient à son dossier médical partagé est-il sécurisé ?

**Réponse attendue :** Par le couple identifiant INS / mot de passe via une liaison HTTPS, complété d'un code à usage unique (OTP) de 6 chiffres.


**rag_E11** (4.11 s, 46 mots)
- [1] ✗ 03_dossier_medical_partage.txt § Création et accès
- [2] ✓ 03_dossier_medical_partage.txt § Création et accès
- [3] ✗ 03_dossier_medical_partage.txt § Introduction

> L'accès du patient à son dossier médical partagé est sécurisé par le couple « identifiant (INS) - mot de passe », via une liaison Internet protégée (HTTPS), auquel s'ajoute un code de 6 chiffres du type OTP (one time password). Les données sont hébergées en France.


**rag_E10** (2.8 s, 10 mots)
- [1] ✗ 03_dossier_medical_partage.txt § Controverses > Mise en œuvre du DMP
- [2] ✗ 03_dossier_medical_partage.txt § Controverses > Mise en œuvre du DMP
- [3] ✗ 03_dossier_medical_partage.txt § Controverses > Mise en œuvre du DMP

> Je ne trouve pas la réponse dans les documents fournis.


**sans_contexte** (3.65 s, 40 mots)

> L'accès sécurisé du patient à son dossier médical partagé utilise des protocoles de chiffrement et de sécurité forte. Les données sont cryptées pour prévenir les fuites. Les utilisateurs ont des identifiants sécurisés pour accéder, avec des vérifications de sécurité supplémentaires.


## Q09 (mecanisme) — Comment un compte Mon espace santé est-il créé et comment peut-on s'y opposer ?

**Réponse attendue :** Création automatique annoncée par courrier électronique ou postal ; l'usager dispose de six semaines pour s'y opposer, et peut ensuite supprimer le compte à tout moment.


**rag_E11** (3.93 s, 45 mots)
- [1] ✓ 04_mon_espace_sante.txt § Opposition à l'ouverture du compte « Mon espace santé »
- [2] ✓ 04_mon_espace_sante.txt § Protection des données > Processus et information
- [3] ✗ 04_mon_espace_sante.txt § Introduction

> Un compte Mon espace santé est créé automatiquement après l'ouverture du compte par le système. Il est possible de s'y opposer en envoyant un courrier électronique ou postal à l'adresse indiquée, qui doit être fait dans les six semaines suivant la création du compte. [2]


**rag_E10** (3.69 s, 42 mots)
- [1] ✗ 04_mon_espace_sante.txt § Protection des données > Durée de conservation des données
- [2] ✓ 04_mon_espace_sante.txt § Opposition à l'ouverture du compte « Mon espace santé »
- [3] ✗ 04_mon_espace_sante.txt § Introduction

> Un compte Mon espace santé est créé sans action de refus individuel, les professionnels de santé peuvent alors l'alimenter. Il est possible de s'y opposer en créant un refus, mais après la création, il reste possible de le supprimer à tout moment.


**sans_contexte** (3.22 s, 33 mots)

> Un compte Mon espace santé est créé en se connectant à son compte Santé Publique France. Pour s'y opposer, il faut contacter directement Santé Publique France pour obtenir une suppression de son compte.


## Q10 (mecanisme) — En quoi consiste la télésurveillance médicale ?

**Réponse attendue :** Un professionnel médical interprète à distance les données de suivi d'un patient et peut prendre des décisions de prise en charge.


**rag_E11** (4.14 s, 42 mots)
- [1] ✓ 02_telemedecine.txt § Actes de cotation en télémédecine
- [2] ✗ 02_telemedecine.txt § Définition
- [3] ✗ 01_e_sante.txt § Domaines concernés par l'e-santé > Téléconsultation

> La télésurveillance médicale consiste à permettre à un professionnel médical d'interpréter à distance les données nécessaires au suivi médical d'un patient, enregistrer et transmettre ces données qui peuvent être automatisées ou réalisées par le patient lui-même ou un professionnel de santé. [1]


**rag_E10** (3.31 s, 14 mots)
- [1] ✗ 01_e_sante.txt § Domaines concernés par l'e-santé > Téléconsultation
- [2] ✗ 02_telemedecine.txt § Application
- [3] ✗ 02_telemedecine.txt § Enjeux éthiques et sociaux > Prise en charge des actes (France)

> La télésurveillance médicale consiste à surveiller à domicile, en ambulatoire, une fonction vitale défaillante.


**sans_contexte** (2.86 s, 17 mots)

> La télésurveillance médicale consiste à surveiller la santé d'un patient à distance, grâce à des outils numériques.


## Q11 (information_precise) — Quelle société héberge les données de Mon espace santé ?

**Réponse attendue :** La société Atos, en France (certifiée hébergeur de données de santé).


**rag_E11** (2.84 s, 11 mots)
- [1] ✗ 04_mon_espace_sante.txt § Introduction
- [2] ✓ 04_mon_espace_sante.txt § Protection des données > Hébergement des données
- [3] ✗ 04_mon_espace_sante.txt § Protection des données > Durée de conservation des données

> La société Atos héberge les données de Mon espace santé. [2]


**rag_E10** (2.76 s, 11 mots)
- [1] ✓ 04_mon_espace_sante.txt § Protection des données > Hébergement des données
- [2] ✗ 04_mon_espace_sante.txt § Protection des données > Durée de conservation des données
- [3] ✗ 04_mon_espace_sante.txt § Le projet

> La société Atos héberge les données de Mon espace santé. [1]


**sans_contexte** (3.19 s, 35 mots)

> Les données de ton espace santé peuvent être hébergées par l'entreprise qui gère ce service. Il est important de vérifier auprès de cette société si elles respectent les réglementations en matière de protection des données.


## Q12 (information_precise) — Quand et par qui le mouvement quantified self a-t-il été lancé ?

**Réponse attendue :** En 2007 en Californie, par Gary Wolf et Kevin Kelly, éditeurs du magazine Wired.


**rag_E11** (3.69 s, 36 mots)
- [1] ✓ 12_quantified_self.txt § Historique
- [2] ✗ 12_quantified_self.txt § Introduction
- [3] ✗ 12_quantified_self.txt § Nom et traduction

> Le mouvement quantified self a été lancé en 2007 en Californie par Gary Wolf et Kevin Kelly, lors de rencontres entre les utilisateurs et les fabricants des outils destinés au suivi de leurs données personnelles. [1]


**rag_E10** (4.46 s, 54 mots)
- [1] ✗ 12_quantified_self.txt § Historique
- [2] ✗ 12_quantified_self.txt § Introduction
- [3] ✗ 12_quantified_self.txt § Nom et traduction

> Le mouvement quantified self a été lancé aux États-Unis aux débuts de la pratique, qui remonte aux années 2000. Les premiers sites comme Automesure ont été créés en France dès 2000 pour promouvoir ces techniques d'automesure. En 2011, le chapitre parisien du mouvement quantified self a été créé sous le nom de QSParis. [1]


**sans_contexte** (2.93 s, 22 mots)

> Le mouvement quantified self a été lancé au début des années 2000, principalement par des chercheurs et des passionnés de santé numérique.


## Q13 (information_precise) — Pour combien de temps le certificat HDS est-il délivré ?

**Réponse attendue :** Pour 3 ans, avec un audit de surveillance chaque année.


**rag_E11** (2.74 s, 12 mots)
- [1] ✓ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Introduction
- [2] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Historique
- [3] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Procédure de certification

> Le certificat HDS est délivré pour une durée de 3 ans. [1]


**rag_E10** (2.85 s, 12 mots)
- [1] ✓ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Introduction
- [2] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Historique
- [3] ✗ 08_certification_des_hebergeurs_de_donnees_de_sante.txt § Exceptions

> Le certificat HDS est délivré pour une durée de 3 ans. [1]


**sans_contexte** (2.84 s, 15 mots)

> Le certificat HDS (Histoire de Santé) est généralement délivré pour une durée de 5 ans.


## Q14 (information_precise) — Quel a été le premier robot chirurgical et quand a-t-il été utilisé pour la première fois ?

**Réponse attendue :** L'Arthrobot, développé en 1983, utilisé pour la première fois à Vancouver le 12 mars 1984.


**rag_E11** (3.71 s, 26 mots)
- [1] ✓ 13_robot_medical.txt § Robots Médicaux
- [2] ✗ 13_robot_medical.txt § Robots Médicaux
- [3] ✗ 13_robot_medical.txt § Les robots médicaux en usages

> Le premier robot chirurgical était l'Arthrobot, développé en 1983 et utilisé pour la première fois le 12 mars 1984 pour une opération orthopédique à Vancouver. [1]


**rag_E10** (3.16 s, 26 mots)
- [1] ✗ 13_robot_medical.txt § Limitations
- [2] ✗ 13_robot_medical.txt § Robots Médicaux
- [3] ✗ 13_robot_medical.txt § Introduction

> Le Da Vinci Surgical System a été le premier robot chirurgical et il a été utilisé pour la première fois à partir des années 1990. [2]


**sans_contexte** (2.95 s, 22 mots)

> Le premier robot chirurgical a été utilisé en 1985 lors d'une opération de débridage de la moelle épinière chez un patient américain.


## Q15 (information_precise) — Quelle entreprise a été sélectionnée en 2026 pour héberger la Plateforme des données de santé à la place de Microsoft Azure ?

**Réponse attendue :** L'entreprise française Scaleway (annonce d'avril 2026).


**rag_E11** (3.28 s, 21 mots)
- [1] ✓ 07_health_data_hub.txt § Histoire
- [2] ✗ 07_health_data_hub.txt § Procédures concernant la protection des données de santé
- [3] ✗ 07_health_data_hub.txt § Procédures concernant la protection des données de santé

> Scaleway a été sélectionnée en 2026 pour héberger la Plateforme des données de santé à la place de Microsoft Azure. [1]


**rag_E10** (3.14 s, 21 mots)
- [1] ✓ 07_health_data_hub.txt § Histoire
- [2] ✗ 07_health_data_hub.txt § Procédures concernant la protection des données de santé
- [3] ✗ 07_health_data_hub.txt § Procédures concernant la protection des données de santé

> Scaleway a été sélectionnée en 2026 pour héberger la Plateforme des données de santé à la place de Microsoft Azure. [1]


**sans_contexte** (2.88 s, 20 mots)

> En 2026, aucune information n'est disponible sur une entreprise ayant été sélectionnée pour héberger la Plateforme des données de santé.


## Q16 (multi_documents) — Quel est le lien entre le dossier médical partagé et Mon espace santé ?

**Réponse attendue :** Le DMP (créé en 2011) est intégré à Mon espace santé depuis 2021-2022 ; les usagers qui avaient un DMP y retrouvent leurs données.


**rag_E11** (3.81 s, 34 mots)
- [1] ✓ 03_dossier_medical_partage.txt § Introduction
- [2] ✓ 04_mon_espace_sante.txt § Introduction
- [3] ✗ 04_mon_espace_sante.txt § Le projet

> Le dossier médical partagé (DMP) a été remplacé par Mon espace santé (MES), qui comprend un dossier médical partagé renouvelé, une messagerie sécurisée, un agenda santé et un catalogue de services numériques de santé.


**rag_E10** (4.0 s, 44 mots)
- [1] ✗ 03_dossier_medical_partage.txt § Historique > Lancement
- [2] ✓ 04_mon_espace_sante.txt § Introduction
- [3] ✗ 04_mon_espace_sante.txt § Protection des données > Droits d'accès

> Le dossier médical partagé est l'ancêtre du Mon espace santé, qui est une extension et une mise à jour de ce concept. Le dossier médical partagé a été expérimenté en 2006, tandis que Mon espace santé a été créé par la loi en 2019.


**sans_contexte** (2.76 s, 18 mots)

> Le dossier médical partagé permet aux patients de consulter leurs informations médicales en ligne, dans leur espace santé.


## Q17 (multi_documents) — Quel est le lien entre HL7 et FHIR ?

**Réponse attendue :** HL7 est une organisation qui définit des standards d'échange de données de santé ; FHIR est un standard développé par HL7, construit sur ses versions précédentes (v2, v3).


**rag_E11** (3.14 s, 18 mots)
- [1] ✓ 16_fast_healthcare_interoperability_resources.txt § Introduction
- [2] ✓ 16_fast_healthcare_interoperability_resources.txt § Description
- [3] ✗ 16_fast_healthcare_interoperability_resources.txt § Implications pour l'informatique médicale

> HL7 a développé le standard FHIR, qui est basé sur les modèles de données précédemment utilisés par HL7.


**rag_E10** (3.01 s, 14 mots)
- [1] ✗ 17_health_level_7.txt § Le nom HL7
- [2] ✗ 16_fast_healthcare_interoperability_resources.txt § Implications pour l'informatique médicale
- [3] ✗ 16_fast_healthcare_interoperability_resources.txt § Standardisation et interopérabilité

> HL7 et FHIR sont liés car FHIR est mis en place sur HL7. [2]


**sans_contexte** (3.51 s, 42 mots)

> HL7 et FHIR sont liés par leur but de standardiser les échanges de données de santé. HL7 a été le premier à définir des standards, tandis que FHIR s'est inspiré de ces fondations pour offrir des fonctionnalités plus modernes et plus rapides.


## Q18 (multi_documents) — Pourquoi l'hébergement des données de santé françaises par Microsoft pose-t-il un problème de souveraineté ?

**Réponse attendue :** Microsoft est soumise à l'extraterritorialité du droit américain (loi FISA, CLOUD Act), en conflit avec le RGPD : risque de transfert des données vers les États-Unis.


**rag_E11** (4.48 s, 53 mots)
- [1] ✓ 06_donnees_de_sante.txt § Protection et souveraineté
- [2] ✗ 07_health_data_hub.txt § Procédures concernant la protection des données de santé
- [3] ✓ 07_health_data_hub.txt § Procédures concernant la protection des données de santé

> L'hébergement des données de santé françaises par Microsoft pose un problème de souveraineté car cela crée un risque de souveraineté sur ces données sensibles, en contradiction avec les règles européennes (RGPD) et les règles américaines (CLOUD Act). Cela peut entraîner une dépendance aux services américains, ce qui est contraire à la souveraineté française.


**rag_E10** (4.4 s, 54 mots)
- [1] ✗ 07_health_data_hub.txt § Procédures concernant la protection des données de santé
- [2] ✓ 07_health_data_hub.txt § Procédures concernant la protection des données de santé
- [3] ✗ 07_health_data_hub.txt § Procédures concernant la protection des données de santé

> L'hébergement des données de santé par Microsoft pose un problème de souveraineté en raison de la loi FISA américaine, qui fait courir le risque aux données hébergées d'être envoyées aux États-Unis. De plus, la CNIL demande de cesser de confier l'hébergement des données à Microsoft et à toute société soumise au droit des États-Unis.


**sans_contexte** (4.45 s, 61 mots)

> L'hébergement des données de santé par Microsoft en France soulève des questions de souveraineté pour plusieurs raisons. D'abord, cela pourrait réduire la maîtrise des données sur le territoire national. Ensuite, cela peut entraîner des contraintes réglementaires et de sécurité plus strictes. Enfin, cela pourrait affecter la capacité de l'État à contrôler et à protéger les informations de santé de ses citoyens.


## Q19 (multi_documents) — Quelles cartes à puce sécurisent l'accès au DMP, et à quoi sert la carte Vitale ?

**Réponse attendue :** La carte Vitale et la carte de professionnel de santé ; la carte Vitale est la carte d'assurance maladie qui justifie les droits du titulaire à la couverture de ses dépenses de santé.


**rag_E11** (4.64 s, 72 mots)
- [1] ✓ 03_dossier_medical_partage.txt § Création et accès
- [2] ✓ 09_carte_vitale.txt § Introduction
- [3] ✗ 09_carte_vitale.txt § Titulaire

> La carte Vitale et la carte professionnel de santé sécurisent l'accès au DMP. La carte Vitale est une carte à puce utilisée pour justifier les droits à la couverture par un organisme de sécurité sociale des dépenses de santé en France. Elle est complémentaire de la carte européenne d'assurance maladie. La carte professionnel de santé est utilisée par les professionnels de santé pour transmettre les informations de facturation à la Sécurité sociale.


**rag_E10** (3.98 s, 44 mots)
- [1] ✓ 03_dossier_medical_partage.txt § Création et accès
- [2] ✗ 09_carte_vitale.txt § Titulaire
- [3] ✗ 09_carte_vitale.txt § Histoire > Carte Vitale 2

> La carte Vitale et la carte professionnelle de santé sécurisent l'accès au DMP. La carte Vitale est une carte à puce personnelle attribuée à tout ayant droit de plus de 16 ans français ou résidant en France, utilisée pour l'accès aux dossiers médicaux partagés.


**sans_contexte** (3.78 s, 50 mots)

> Les cartes à puce sécurisent l'accès aux DMP (Données Médicales Personnelles) pour les patients. La carte Vitale est un système de carte à puce utilisé en France pour gérer les données médicales des patients. Elle permet de sécuriser l'accès à ces données entre les professionnels de santé et les patients.


## Q20 (multi_documents) — Quelles sont les composantes de l'e-santé et comment la télémédecine et la santé mobile s'y rattachent-elles ?

**Réponse attendue :** L'e-santé regroupe télésanté, télémédecine, m-santé et robotique ; la télémédecine en est une composante majeure et la mHealth un sous-segment.


**rag_E11** (4.7 s, 52 mots)
- [1] ✓ 01_e_sante.txt § Introduction
- [2] ✓ 01_e_sante.txt § Domaines concernés par l'e-santé
- [3] ✓ 02_telemedecine.txt § Introduction

> L'e-santé englobe la télésanté, la télémédecine, la m-santé (comprising l'ensemble des objets connectés et des applications mobiles) et la robotique. La télémédecine est une composante de l'e-santé qui permet les prestations de santé à distance. La m-santé, elle, inclut les applications mobiles et les objets connectés, qui font également partie de l'e-santé.


**rag_E10** (4.28 s, 36 mots)
- [1] ✗ 01_e_sante.txt § Domaines concernés par l'e-santé > Santé mobile
- [2] ✓ 01_e_sante.txt § Introduction
- [3] ✗ 02_telemedecine.txt § Définition

> L'e-santé regroupe la télésanté, la télémédecine, la m-santé (objets connectés et applications mobiles) et la robotique. La télémédecine fait partie de la télésanté, tandis que la m-santé concerne les objets connectés et les applications mobiles. [2]


**sans_contexte** (4.55 s, 73 mots)

> L'e-santé englobe l'ensemble des services de santé offerts à distance, comme la télémédecine. Elle comprend également les applications mobiles de suivi de santé, les sites web de santé publique, et les systèmes de gestion de santé. La télémédecine utilise ces composantes pour assurer des consultations médicales à distance. Les applications de santé mobile, quant à elles, permettent aux patients de surveiller leur santé, de suivre des traitements et de communiquer avec leur médecin.
