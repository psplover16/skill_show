#!/usr/bin/env python3
"""Rebuild 4x4 contact sheets from adopted frames after 2027-01-02 repair round."""
from PIL import Image, ImageDraw
from pathlib import Path
BASE = Path(__file__).parent
M = "media-generation-coral-guardian-"
ADOPTED = {
 "racial": [
  M+"racial-f01-0-960fe679-4dcc-4454-b161-8174e5b5808b.png",
  M+"racial-f02-0-9a7ff469-f9fd-4eea-8cb6-b663b38e0e61.png",
  M+"racial-f03-repa-0-e9178cdf-3c90-46aa-bfb5-9e1c334248b7.png",
  M+"racial-f04-repa-0-0f504134-195c-4b02-b7aa-d72557da5174.png",  # f04 repair2d adopted with defect
  M+"racial-f05-0-7e6016fc-5baf-4cb9-bf3e-eef1a2da0991.png",
  M+"racial-f06-0-f9982ab0-ebe1-4871-926c-fc5966521c93.png",
  M+"racial-f07-0-1ad9edf0-50d2-4dfd-b683-d2e66d3847c9.png",
  M+"racial-f08-0-c87a8e16-a9a4-4b70-a83d-39de2b909775.png",
  "f09-key.png",
  M+"racial-f10-0-88079958-2559-4091-93dc-b29c2e1118aa.png",
  M+"racial-f11-0-1b4b81cb-cd3f-4a1a-ac30-6e97e638b8f3.png",
  M+"racial-f12-repa-0-30fb25a8-47f2-4b07-b5fe-405b83ab518a.png",
  M+"racial-f13-repa-0-594937a1-aa01-4933-aee1-00dd83636c60.png",
  M+"racial-f14-0-ed53f2a2-4814-4eba-b646-2772861a45da.png",
  M+"racial-f15-0-ff870660-028d-4549-9c54-5d17b44983ee.png",
  M+"racial-f16-0-184139a5-cb8b-4b64-9826-8133787833da.png"],
 "attack": [
  M+"attack-f01-v2-0-2e22c782-7b5c-4214-8be2-4ebef88ba9bb.png",
  M+"attack-f02-v2-0-a3b0af2b-8094-46a0-b86f-922d2768a36e.png",
  M+"attack-f03-0-0b028864-b600-45ba-8944-9d5ded65ca8a.png",
  M+"attack-f04-repair3a-0-1c25b82d-adbf-44a2-9f90-ad15fc642809.png",
  M+"attack-f05-redo-0-bce3e28d-526b-4f33-a59c-04afe886f647.png",
  M+"attack-f05-0-4b7cc3f3-6877-4dc8-a871-a53dee09bb0b.png",
  M+"attack-f07-repair3b-0-a3a9f874-5d00-480d-873c-099050dd3830.png",
  M+"attack-f08-repa-0-19a9e257-4ad5-4b71-8f6c-30864f7c974b.png",
  M+"attack-f09-0-95800d39-09b4-4ebd-ae7a-ac94d7f625ed.png",
  "f10-key.png",
  M+"attack-f11-0-8b5ec14b-db7e-48ac-a75c-4efb937ef17d.png",
  M+"attack-f12-0-90e61d2c-9c06-4f00-b649-b4cc58735d75.png",
  M+"attack-f13-0-c14c9728-529f-4135-b967-b786cd097cd2.png",
  M+"attack-f14-0-79b2bdd0-6613-4777-bbc2-bd47bb23c3ba.png",
  M+"attack-f15-0-f0fb3967-b048-481a-b0fb-8eaac611056d.png",
  M+"attack-f16-0-50444169-4ec3-44cf-952b-3999673993a3.png"],
 "move-a": [
  M+"move-a-f01-0-3acd61c2-7335-4b2f-b98b-f97b243f0824.png",
  "f02-key.png",
  M+"move-a-f03-0-7641c8b5-b970-4bbe-9b7e-a32bc6465aee.png",
  M+"move-a-f04-edit-0-25d178de-7347-41f8-a3fd-b76699d0e65a.png",
  M+"move-a-f05-edit-0-d694178c-7550-4dcf-937e-add43f204a22.png",
  M+"move-a-f06-repa-0-17bbf9c3-adf4-4142-bb07-3e4b4145983e.png",
  M+"move-a-f07-repa-0-734f131d-a141-43e1-8245-f97bc80461a0.png",
  M+"move-a-f08-0-ed71224a-f7d6-4081-9eee-da8a08915cd5.png",
  M+"move-a-f09-0-9f68bf8a-3a76-4579-8f7e-96a107117872.png",
  M+"move-a-f10-0-c0f13ae0-8b55-4de8-a8db-9e1fd18b35ad.png",
  M+"move-a-f11-0-1adb3647-5314-4c31-915f-3f891574bb4f.png",
  M+"move-a-f12-repa-0-3ddb8405-15b5-495d-a723-8b8032e07e3c.png",
  M+"move-a-f13-repa-0-62982b16-15c8-407c-a674-1ca673bb5f55.png",
  M+"move-a-f14-repa-0-c354a113-60fc-4ac1-9f63-24b9f6d3263b.png",
  M+"move-a-f15-repa-0-2cec0cb3-8659-4d25-992a-126fdb78be3b.png",
  M+"move-a-f16-0-9570e3b3-d469-48ed-8afe-1e4bb774c378.png"],
 "skill": [
  M+"skill-f01-0-6f29ce79-5de8-4f6d-abc4-361e5b641418.png",
  M+"skill-f02-0-aa94d59e-7cfd-461f-950d-e13a974ca4ce.png",
  M+"skill-f03-0-54abad6c-4eba-43c5-a9c8-2eac9b4c5d9a.png",
  M+"skill-f04-0-c29a889a-70c0-4b8f-9d9d-ffaa74e10c91.png",
  M+"skill-f05-0-9f1335d0-f430-4ed1-a4ad-dfb504606502.png",
  M+"skill-f06-0-7b9c5bb2-c91e-4186-b262-f3e8378297e8.png",
  M+"skill-f07-edit-0-264f0a5e-b717-4af2-9cc9-18135c7fa7b8.png",
  M+"skill-f08-0-6de627cd-aebd-4786-b475-57fcb6bfd234.png",
  "f09-key.png",
  M+"skill-f10-0-9468c713-afb8-40af-963f-9d9ee7497a62.png",
  M+"skill-f11-0-9dd67d20-a5d2-452d-b46d-80f693ca1e30.png",
  M+"skill-f12-0-654273b9-7940-4adc-b3e1-0f88a89111be.png",
  M+"skill-f13-0-026790c1-863e-40a2-ae1d-a5413a903b59.png",
  M+"skill-f14-v2-0-cbbb6841-00dd-45f8-a2c1-d8ac4c5b49fe.png",
  M+"skill-f15-v2-0-a41e3e71-9b97-456d-8fb0-acaaa3a8c78d.png",
  M+"skill-f16-0-9df2ff48-c700-451e-8512-4d55fdfac902.png"],
 "idle": [
  "f01-master.png",
  M+"idle-f02-retry-0-bc39f881-5096-412f-b9ab-cab8978518dc.png",
  M+"idle-f03-0-6a83411b-0b19-4d74-b803-573ed994db07.png",
  M+"idle-f04-0-7de2ec38-0f4b-4b5f-ad4e-0d6df8f9568b.png",
  M+"idle-f05-0-54ed94ee-9f90-4e23-a098-f3a50defce8a.png",
  M+"idle-f06-0-a1eec536-de6b-4b74-9ca7-a734406514f5.png",
  M+"idle-f07-0-b7d033fa-113e-4fad-8658-d3c47045626c.png",
  M+"idle-f08-0-9201fc91-460f-47ad-ba43-e37567b08e8a.png",
  M+"idle-f09-retry-0-f665464f-eb06-41fd-98f5-212a1cde49d7.png",
  M+"idle-f10-0-6c216eb2-a4fb-48fd-8ad0-ed169c73584a.png",
  M+"idle-f11-0-2d421b93-dd2a-49c9-8023-d04093095122.png",
  M+"idle-f12-repair-0-8b4c97f7-8734-45f1-a01e-8d545d93fe50.png",
  M+"idle-f13-0-b42ad1c9-d666-4167-82fa-9b27ef750e4c.png",
  M+"idle-f14-0-35203f23-8f81-4f74-9e54-c75164b7599e.png",
  M+"idle-f15-0-a83898ca-e01e-493f-a5e5-fb1b4f9f19c4.png",
  M+"idle-f16-retry-0-d7304342-5f41-4dbe-9c9d-bab2f543313a.png"],
}
CELL, LABEL = 384, 28
for action, files in ADOPTED.items():
    sheet = Image.new("RGB", (CELL*4, (CELL+LABEL)*4), (16,20,28))
    d = ImageDraw.Draw(sheet)
    for i, fn in enumerate(files):
        x, y = (i%4)*CELL, (i//4)*(CELL+LABEL)
        d.text((x+8, y+8), f"f{i+1:02d}" + ("" if fn else " MISSING"), fill=(255,255,255))
        if fn:
            p = BASE/"frames"/action/"source"/fn
            assert p.exists(), p
            im = Image.open(p).convert("RGB").resize((CELL,CELL), Image.LANCZOS)
            sheet.paste(im, (x, y+LABEL))
    out = BASE/"frames"/action/"contact.png"
    sheet.save(out)
    print(out, sheet.size)
