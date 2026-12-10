/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  programmeSidebar: [
    {
      type: "category",
      label: "Notre année",
      items: [
        "programme/progression",
        "programme/competences-base",
        "programme/evaluation",
      ],
    },
  ],
  activitesSidebar: [
    {
      type: "category",
      label: "2026-2027 : l'année de l'Histoire",
      collapsed: false,
      items: [
        "activites/poilus-memoire",
        "activites/poilus-galerie",
        "activites/robots-parcours",
        "activites/mission-ordinateur",
        "activites/cap-sizun-scratch",
        "activites/tp1-machine-temps",
        "activites/tp2-gazette-temps",
        "activites/tp3-podcast-histoire",
      ],
    },
    {
      type: "category",
      label: "Archives 2025-2026",
      collapsed: true,
      items: [
        "activites/tp1-scratch-noel",
        {
          type: "category",
          label: "TP2 : Podcast Écologie",
          items: [
            "activites/tp2-ecologie",
            "activites/tp2-cm1",
            "activites/tp2-cm2",
            "activites/tp2-pollution-nature",
            "activites/tp2-pollution-air",
            "activites/tp2-animaux",
            "activites/tp2-gaspillage",
            "activites/tp2-ecologie-ecole",
          ],
        },
        "activites/tp3-podcast-aventure",
      ],
    },
    "activites/kahoot",
    {
      type: "category",
      label: "Outils Générateurs",
      items: [
        "activites/chasse-au-tresor",
        "activites/labyrinthe-multiplications",
      ],
    },
  ],
  ressourcesSidebar: [
    "ressources/notre-site-maison",
    {
      type: "category",
      label: "Pour comprendre",
      items: [
        "ressources/programme-officiel",
        "ressources/outils",
        "ressources/briques-scratch",
      ],
    },
  ],
};

export default sidebars;
