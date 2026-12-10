---
title: "Scratch : le guide du Cap Sizun"
description: "Une carte muette du Cap Sizun, six points mystère et un goéland à programmer dans Scratch."
image: /img/cap-sizun/og-cap-sizun.png
---

# Le guide du Cap Sizun 🗺️🐦

En géographie, tu découvres le **Cap Sizun**. Aujourd'hui, tu vas en faire une **carte qui parle** ! Un goéland survole la carte avec les flèches du clavier, et chaque fois qu'il passe sur un lieu, il te dit ce que c'est.

:::tip Toutes les briques
Tu cherches une brique ? Elles sont toutes expliquées sur la page [Les briques Scratch](/docs/ressources/briques-scratch).
:::

:::info Ce que tu vas apprendre
- Faire bouger un lutin avec les **flèches du clavier**
- Faire **réagir** un lutin quand un autre le touche
- Compter avec une **variable**
:::

## Étape 1 — Les 6 points mystère 🔍 (10 min)

Voici la carte du Cap Sizun. Elle est **muette** : il n'y a aucun nom, seulement **6 points rouges**.

![Carte muette du Cap Sizun avec 6 points rouges](/img/cap-sizun/carte-cap-sizun.svg)

Ces 6 points cachent ces 6 lieux, mais **dans le désordre** :

- Audierne
- la Pointe du Raz
- la Baie des Trépassés
- le phare de la Vieille
- l'Île de Sein
- la Pointe du Van

Avec ta leçon de géographie, **retrouve quel lieu se cache derrière chaque point**. Note-le sur ta feuille.

Puis, pour **chaque lieu**, écris **une phrase** avec tes mots. Exemple : _« Ici, c'est Audierne, un port de pêche. »_

:::tip Une phrase courte
Le goéland va la dire dans une bulle : une seule phrase, c'est parfait !
:::

## Étape 2 — Le décor : la carte 🗺️ (5 min)

1. [Télécharge la carte muette](pathname:///img/cap-sizun/carte-cap-sizun.svg) (clic droit → **Enregistrer le lien sous…**).
2. Ouvre **Scratch** et crée un nouveau projet.
3. En bas à droite, survole **Choisir un arrière-plan** → **Importer** et choisis le fichier `carte-cap-sizun.svg`.

La carte a exactement la taille de la scène Scratch : les 6 points tombent pile au bon endroit !

## Étape 3 — Le goéland qui vole 🐦 (15 min)

:::tip Regarde d'abord le making-of 🎬
On t'explique tout le programme, brique par brique : regarde les briques s'emboîter et le goéland réagir sur la scène.

<video controls preload="none" poster="/img/cap-sizun/making-of-affiche.jpg" style={{width: "100%", borderRadius: "12px"}}>
  <source src="/video/cap-sizun-making-of.mp4" type="video/mp4" />
  Ton navigateur ne sait pas lire cette vidéo.
</video>
:::

1. Supprime le chat (clic droit → **supprimer**).
2. Ajoute **notre goéland** : [télécharge le lutin Goéland](pathname:///scratch/goeland.sprite3), puis dans Scratch survole **Choisir un sprite** (en bas à droite) → **Importer** et choisis le fichier `goeland.sprite3`.
   Tu préfères ? Choisis un oiseau dans la bibliothèque, ou dessine ton propre goéland, et renomme-le **Goéland**.

   ![Les deux costumes du goéland : ailes hautes et ailes basses](/img/scratch/goeland-ailes-hautes.svg) ![](/img/scratch/goeland-ailes-basses.svg)
3. Rends-le plus petit, puis programme-le :

![Programme du goéland : quand le drapeau vert est cliqué, mettre la taille à 40 %, aller à x: -180 y: 0](/img/scratch/programme-goeland-depart.svg)

4. Pour chaque flèche, un petit programme :

![Quatre programmes : flèche haut ajouter 10 à y, flèche bas ajouter -10 à y, flèche droite ajouter 10 à x, flèche gauche ajouter -10 à x](/img/scratch/programme-fleches.svg)

✅ **Teste !** Clique sur le drapeau vert : ton goéland vole-t-il partout sur la carte ?

## Étape 4 — Les lieux qui parlent 📍 (20 min)

Chaque lieu est un **petit lutin** : une pastille, un drapeau ou une étoile.

1. Ajoute un lutin pastille (par exemple **Button1** ou **Star** dans la bibliothèque), rends-le petit et pose-le sur le point rouge d'**Audierne**. Renomme-le **Audierne**.
2. Donne-lui ce programme :

![Programme de la pastille : quand le drapeau vert est cliqué, montrer, attendre jusqu'à ce que touche le Goéland, dire Ici c'est Audierne un port de pêche pendant 3 secondes, cacher](/img/scratch/programme-pastille.svg)

3. Clic droit sur la pastille → **dupliquer**. Déplace la copie sur un autre point rouge, renomme-la et **change la phrase**. Recommence pour chaque lieu !

✅ **Teste !** Le goéland passe sur chaque lieu : la phrase s'affiche-t-elle, puis la pastille disparaît-elle ?

:::tip Pourquoi « cacher » ?
Une fois le lieu visité, la pastille disparaît : comme ça, tu vois tout de suite les lieux qu'il te reste à découvrir !
:::

## Défi ⭐ — Le compteur de lieux

1. Dans **Variables**, crée une variable **lieux visités**.
2. Dans le programme du **Goéland**, au début :

   ![mettre lieux visités à 0](/img/scratch/mettre-variable.svg)

3. Dans **chaque pastille**, juste avant **cacher** :

   ![ajouter 1 à lieux visités](/img/scratch/ajouter-variable.svg)

4. À la fin du programme du Goéland :

![Fin du programme du goéland : attendre jusqu'à ce que lieux visités = 6, dire Bravo tu connais le Cap Sizun pendant 3 secondes](/img/scratch/programme-bravo.svg)

Si tu n'as pas 6 lieux, remplace le **6** par ton nombre de lieux !

## Défi ⭐⭐ — Encore plus fort

- Ajoute un **son** de vague ou de mouette quand le goéland arrive sur un lieu (catégorie **Son**).
- Le goéland **change de costume** pendant qu'il vole pour battre des ailes : notre goéland en a deux, **ailes hautes** et **ailes basses**. Essaie `costume suivant` dans une boucle `répéter indéfiniment`, avec `attendre 0.2 secondes` !
- Ajoute une **question** à la fin : `demander « Quel est ton lieu préféré du Cap Sizun ? » et attendre`.

## Étape 5 — On s'échange les cartes 🔄 (10 min)

Change de place avec ton voisin et visite **sa** carte du Cap Sizun. A-t-il trouvé une phrase que tu ne connaissais pas ?

:::info Le savais-tu ?
Ton goéland ne voit pas la carte : il « sait » seulement qu'il touche une pastille. C'est toi qui as tout programmé, et c'est ta leçon qui lui donne ses phrases !
:::

:::tip Teste-toi ! 🎮
Tu connais bien tes briques ? Joue au [Kahoot « Scratch — le guide du Cap Sizun »](https://create.kahoot.it/share/scratch-capsizun/3168ba32-bc54-4819-b537-10427815c1e8) : 16 questions sur les lutins, les flèches, les pastilles et le compteur.
:::

## La correction : le vol du goéland 🐦✈️

Tu as fini ta carte ? Alors vérifie tes réponses ! Le goéland survole **pour de vrai** les 6 lieux du Cap Sizun, vus du ciel, puis te montre une photo de chacun.

:::caution Attends d'avoir fini !
Cette vidéo donne **toutes les réponses** de l'étape 1. Regarde-la seulement quand tes 6 points ont un nom.
:::

<video controls preload="none" poster="/img/cap-sizun/survol-affiche.jpg" style={{width: "100%", borderRadius: "12px"}}>
  <source src="/video/cap-sizun-survol.mp4" type="video/mp4" />
  Ton navigateur ne sait pas lire cette vidéo.
</video>

As-tu trouvé les 6 lieux ? Lequel était le plus difficile ?

<small>
Carte : © les contributeurs d'[OpenStreetMap](https://www.openstreetmap.org/copyright), licence ODbL.
Vue aérienne : IGN — BD ORTHO, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
Photos (Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr)) :
Audierne par [Gzen92](https://commons.wikimedia.org/wiki/File:Port_(Audierne)_(1).jpg),
Pointe du Van par [Jeanne Menjoulet](https://commons.wikimedia.org/wiki/File:Pointe_du_Van,_Bretagne.jpg),
Baie des Trépassés par [Moreau.henri](https://commons.wikimedia.org/wiki/File:950_Baie_des_Tr%C3%A9pass%C3%A9s.jpg),
Pointe du Raz par [Jean-Pol Grandmont](https://commons.wikimedia.org/wiki/File:0_La_Pointe_du_Raz_%C3%A0_Plogoff_(1).JPG),
phare de la Vieille par [Zairon](https://commons.wikimedia.org/wiki/File:Finist%C3%A8re_Pointe_du_Raz_Phare_de_la_Vieille_1.jpg),
Île de Sein par [Gzen92](https://commons.wikimedia.org/wiki/File:Plage_(%C3%8Ele-de-Sein)_(1).jpg).
La vidéo « Le vol du goéland » est publiée sous licence CC BY-SA 4.0.
</small>
