// Public recording links expire on 14 December 2027.
const RECORDINGS = {
  "P1": "https://jkk-store.sze.hu/api/integrations/public/a78fbe56-19e7-4bbc-afb8-d5b713d135c6/P1-2026-11-27.mcap?expires=1828784283658&signature=1edbf20296f821e828025956c43dd2692aadbcc3134e74f2ca0ef0ab45288eb1&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "P2": "https://jkk-store.sze.hu/api/integrations/public/7a164235-71ea-46c0-9ac5-6346d686d56f/P2-2026-11-27.mcap?expires=1828784283681&signature=32f9f21998ee219d13ca6d39f2e213501b138acf1088e53228db07afbe537ac8&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S7": "https://jkk-store.sze.hu/api/integrations/public/4d165101-ce48-4bff-be58-ac8d14f59e24/S7-2026-11-27.mcap?expires=1828784284154&signature=46e13e80995bfc47b9bdaaedef992385604457c1dda13777f93a2ff767a3b15c&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S8": "https://jkk-store.sze.hu/api/integrations/public/b1746db7-154b-44db-968c-987688ca43b9/S8-2026-11-27.mcap?expires=1828784284176&signature=6c0073de1a459ac2d7216d54170c1dd57933606737f3aea33f613775950ca127&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S9": "https://jkk-store.sze.hu/api/integrations/public/1219aaef-677f-476e-8aca-29fb009744d5/S9-2026-11-27.mcap?expires=1828784284198&signature=48b10a36d7e97bf4591d4e7d23bde6116ff28af99d2d8d199aa00657a420c449&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S10": "https://jkk-store.sze.hu/api/integrations/public/25850eb9-c551-4e4a-ab0f-a98d908bb1cc/S10-2026-11-27.mcap?expires=1828784283806&signature=275aaf244ea8534e4c639b71eda251ecb4f4f20bd3ed0c8c013e7597d1a3c550&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "P3": "https://jkk-store.sze.hu/api/integrations/public/8b710a24-a6a8-45dc-9390-1cfb4beed85f/P3-2026-11-27.mcap?expires=1828784283704&signature=0d4f85e11da13f87fedc8d688702e9f0c23d6df05fc8fde7974f1de8ba85d1a8&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S11": "https://jkk-store.sze.hu/api/integrations/public/20475361-bf4c-402a-9d9f-14e800017c1f/S11-2026-11-27.mcap?expires=1828784283830&signature=38f40debb54aff9eb540c458d89dad84d2faa9cf430bb0fa318f91149267c165&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S12": "https://jkk-store.sze.hu/api/integrations/public/c243737e-0347-4f91-aa69-292b87426581/S12-2026-11-27.mcap?expires=1828784283855&signature=9246c90a70d02d93a48e244c6886ae446653e7e826a6f836fbeea5c1e16d5c13&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S13": "https://jkk-store.sze.hu/api/integrations/public/0c71fa95-1e27-44dc-b383-bf24380772bf/S13-2026-11-27.mcap?expires=1828784283882&signature=cc84f6aeeb1ac69bbc6f2c1dab39251b8eef071ef5ac20af4ec6a74c3bda29eb&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S14": "https://jkk-store.sze.hu/api/integrations/public/9524a9da-bbfe-4f30-aae0-32352ae40446/S14-2026-11-27.mcap?expires=1828784283905&signature=e3218828aba88de0b7403960f2211fe6e435c8cfabfab24e69c0bfc192ade75a&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S15": "https://jkk-store.sze.hu/api/integrations/public/01847f87-bae1-4b2c-acfc-177fca34b31a/S15-2026-11-27.mcap?expires=1828784283927&signature=5229ccb85fc963b4bd0e2bb401a0c7fc22887ca46a3b1ff91cd99cd33725c24e&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "P4": "https://jkk-store.sze.hu/api/integrations/public/804fcdcf-ab0f-4a82-901c-93d5dcf1b77a/P4-2026-11-27.mcap?expires=1828784283730&signature=f1e511ca42eca622729ccea0eed7d18c469c7fd02d1c63f2f608bf926a112013&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "P5": "https://jkk-store.sze.hu/api/integrations/public/8fdce0da-76cb-4fa6-8024-83b0f043b591/P5-2026-11-27.mcap?expires=1828784283755&signature=ff74b37a6de3dc60f3e5fb80e3a653132952c90cff77aa1edaa5412e344f5c09&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S16": "https://jkk-store.sze.hu/api/integrations/public/2fa6f1e2-dc72-4fa0-896f-e74391666c44/S16-2026-11-27.mcap?expires=1828784283950&signature=8e52fd67c4cca182cc39f26444b4f60d8717bff0a5044620b1ea72824f96b3f2&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S17": "https://jkk-store.sze.hu/api/integrations/public/902d1dc2-831e-4a76-b227-6693e7fe6dae/S17-2026-11-27.mcap?expires=1828784283972&signature=f139451b775a167c9be2d8e68d001a8380775d49860f19f1112a4215503cbea9&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S18": "https://jkk-store.sze.hu/api/integrations/public/fdc52798-6cf6-46f5-aeba-126fcac594ee/S18-2026-11-27.mcap?expires=1828784283994&signature=98a2232524fe6cf9695d982d5b73d889ea836a8c68ed21cc488f8cf9ff5b0feb&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S19": "https://jkk-store.sze.hu/api/integrations/public/f5359e96-cded-4b58-93c5-a142e7c28d91/S19-2026-11-27.mcap?expires=1828784284019&signature=9e1d6a78af77931008965e00b85c8240ef4138d38274e11a23d40f5528ca14d3&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "P6": "https://jkk-store.sze.hu/api/integrations/public/1e06ae2f-4811-43a6-89a9-e0a8433cfe59/P6-2026-11-27.mcap?expires=1828784283781&signature=01de767e3dc331a5bc52506885aaf915c40b3aec39d7f690f9f754175ddee5be&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S20": "https://jkk-store.sze.hu/api/integrations/public/f0a29fbc-0bab-4db5-9269-c1a45f84dd69/S20-2026-11-27.mcap?expires=1828784284041&signature=dfb36f22cd9b06344e8d77fa1233da6e1c968bdc52115a873d825139a97e1c13&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S21": "https://jkk-store.sze.hu/api/integrations/public/1ee6b62f-4e32-4f96-abcf-54d6a0c13d1a/S21-2026-11-27.mcap?expires=1828784284064&signature=f68f45afbf230b2094a8166b3b3400964f20b66e445b09f85665047b00831ba0&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S22": "https://jkk-store.sze.hu/api/integrations/public/a39ad377-855f-4819-812c-eda3ec079461/S22-2026-11-27.mcap?expires=1828784284087&signature=7fef768ee52a0fcdce72672b881b5cd8478527525b32180376237f3520d09f0c&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S23": "https://jkk-store.sze.hu/api/integrations/public/e47f382c-0007-43ee-a3f7-d70948706511/S23-2026-11-27.mcap?expires=1828784284109&signature=c93c6781b001d7a7622a67f2cc80f8cc9a0ed2a91a5a11389ef1d69ad6506f48&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
  "S24": "https://jkk-store.sze.hu/api/integrations/public/a9b5bb5b-eccf-4f1f-94ab-646208e6240a/S24-2026-11-27.mcap?expires=1828784284133&signature=f59d5467418302c82ff2364299eeb5b3060427ffc3111289ea7b7b72ceeb4c1a&u=ea65bdd4-d327-40cd-8da6-316d85b939af",
};

document.querySelectorAll(".recording-link").forEach((link) => {
  const url = RECORDINGS[link.dataset.recording];
  if (url) {
    link.href = url;
  } else {
    link.classList.add("is-missing");
    link.textContent += ", available soon";
  }
});
