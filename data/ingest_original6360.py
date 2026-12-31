"""Selected complete original-register spreads, mixed Latin and historical Cyrillic.
Source literals are never replaced by transliterations. No identity merges here.
"""
import csv,sqlite3,uuid,re,json
from pathlib import Path
try:
 from .ingest_births import person_name, surname_token, norm_g, surname_guess
except ImportError:
 from ingest_births import person_name, surname_token, norm_g, surname_guess
BASE=Path(__file__).parent
REF='TsDIAL 201/4a/6360 — Voloshcha original births'
URL='https://archium.tsdial.archives.gov.ua/file-viewer/143633'
PAGES={
8833:('1552973','9227f5d8edae6dc7f7b3b5266536cae2ead28401cb9991e0b00501f22d007383',15,'50–51','Latn'),
8839:('1552988','07385a98a298d8e16478122755a2eaea9ac769233f6beb0d9e5be3fbc06fbee2',17,'62–63','Cyrl'),
8853:('1552893','9f6a64621e8c4b3e5e12a7115a24d2a0794f987ca4128a5a1c2ba882da7a5f38',15,'left printed 68 (sequence 86), right 87','Cyrl'),
8865:('1552983','381689c95aa802d65d6507f9194580f9ab1b1a32742d3792a240b40301c1636e',12,'106–107','Cyrl'),
8876:('1552957','cf0f75a534d2555c647e9a8fcc877d7380b0b7c000f42e823e7e47c07308b9d5',12,'124–125','Cyrl')
}
PAGES.update({8806: ('1552950', '3d16a4dba7486b1c954273c8b5a4f145ba5e2d2ec1250490a0490d79819a3745', 5, 'first surviving damaged leaf', 'Latn'), 8807: ('1552892', '1cbd5dcb2451a4f555ce816b7c85f356ff4589d6aaf06d4aee7597628bb43787', 7, '2–3', 'Latn'), 8808: ('1552976', '04399cbae2734fafc0f04800972a64c71b9d057591c235c1756088cb9dee2438', 9, '4–5', 'Latn'), 8809: ('1552884', 'c30dce9fadcc4d7ee05b68171224250498f33c8aa9135bbcdf75d0e31222084a', 9, '6–7', 'Latn'), 8810: ('1552912', 'ca3ea8163bd9ec6f523c1a249b6f7ea0705a6cb832b9f7c7f505629b4173bc57', 11, '8–9', 'Latn'), 8811: ('1552999', '47c51948bdb57b9b4d729f6bc8fcf4d82dd7ae9f6add3b88aa36410c5596d8da', 12, '10–11', 'Latn'), 8812: ('1553038', 'abb5ac99207880bed64f6211f77538ce00fee5e00c6e1acbe66440e554bed4cc', 9, '12–13', 'Latn'), 8813: ('1553009', 'eeacfbfc30795143dcb75aaadae1078d1b6e6f73ea8c0d0dfbd278edb435f805', 14, '14–15', 'Latn'), 8814: ('1553026', 'e08823ca9513e2b0488ed63a8dbf2607edfbb4102845ca7253bf9b0c74579bf1', 10, '16–17', 'Latn'), 8816: ('1553036', '849608612d39d62da1e2ec97f0e035d9961f6a8cb76343ead0994695aa880054', 12, '18–19', 'Latn'), 8818: ('1552933', 'd625a649ca540bf91b4ec5f3f0dbf23542ecab530a0b543dd2a5ec006c0e4370', 11, '20–21', 'Latn'), 8819: ('1553010', 'ba59f4b241f834a5a9e1f98dc987c001064d29e61fae1c8bccb81049fac60c0e', 13, '22–23', 'Latn'), 8820: ('1552894', '5afcfeb9be44d98f96fb7258b0e3c566a743b1bdd910a074c876d395446eab72', 14, '24–25', 'Latn'), 8821: ('1552905', '538601e59bc40bad47c17c78a9bb7cf8ce28a85edc38d54099be3537bbc84fcf', 14, '26–27', 'Latn'), 8822: ('1552886', 'e1842fc9ae1b72c3b206285361ba770ebaa1200ef14fa5a5856af3ca30e0f77d', 9, '28–29', 'Latn'), 8823: ('1553040', '26e3fc064e405bbe7841886ce535d689d4aa127cffed22ab135b6323191937b1', 11, '30–31', 'Latn'), 8824: ('1553008', '43c360f4c3baa4cec4362d02cbe48500d8a07a798bf0c5344f360b0b2160b3ac', 11, '32–33', 'Latn')})
PAGE_NOTES={8806: 'Partial first surviving leaf; 5 records/fragments, no claim of coverage before May 1861.', 8807: 'Damaged pages; 10 physical rows, 7 local records/fragments, Maynicz left row4 and right rows3–4 excluded.', 8808: '10 physical rows; 9 local entries and 1 explicit Maynicz row excluded.', 8809: '13 physical rows; 9 local entries and 4 explicit Maynicz rows excluded.', 8810: '14 physical rows; 11 local entries and three explicit Maynicz rows excluded (left1,2,7).', 8811: '15 physical rows; 12 local entries, Maynicz left3,5,7 excluded.', 8812: '13 physical rows; 9 local entries, including one Israelite birth with two witnesses and no baptism; Maynicz left4,6 right5,6 excluded.', 8813: '14 local birth entries.', 8814: '14 physical rows; 10 local entries, Maynicz left2,7 right5,7 excluded.', 8816: '14 physical rows; 12 local entries, Maynicz left3,5 excluded; paternal acknowledgment on right2.', 8818: '14 physical rows; 11 local entries, Maynicz left4,5 right5 excluded.', 8819: '14 physical rows; 13 local children in 12 local rows, including one twin pair; Maynicz left2 and right1 (twin girls) excluded.', 8820: '14 local birth entries.', 8821: '14 physical rows; 14 local children in 13 rows including twin pair; right3 explicitly birth at imperial prison Łąka excluded.', 8822: '14 physical rows; 9 local entries; Maynicz left1,6 right2,3,5 excluded.', 8823: '14 physical rows; 11 local entries; Maynicz left3,6 right4 excluded.', 8824: '13 physical rows; 11 local children in 9 local rows, including two twin pairs; Maynicz left2,4 right3,4 excluded.'}
PAGES.update({8825: ('1553034', '78ac58ac835c6b012c14ff831d4ffa589b35ea7a0d9bb122729398196488bf6d', 12, '34–35', 'Latn'), 8826: ('1553041', '6250bb06298fe59222a2505609c1b656e2f5b4ae391222c9e01eeb1773eec723', 12, '36–37', 'Latn'), 8827: ('1552877', 'ac1c03ecc339565593b9bf9cf84d02798936eae479e05eb9a0af29cf5ab8fc37', 11, '38–39', 'Latn'), 8828: ('1553018', '2c32803f89fe8b7ef44a7207c562a7368a762cc2d2e5eb90a230a730ea66b1f5', 14, '40–41', 'Latn'), 8829: ('1553004', '83a3567989402f5f693de9f21b9ad1a9f2277779f2265bd31bbb46e3e4ea91e8', 10, '42–43', 'Latn'), 8830: ('1553037', 'daedb3723d5c3dbc21f9e10e6e37ef8bdc81d4aeee10122bcf729bae05f8b0dd', 11, '44–45', 'Latn'), 8831: ('1552889', 'da6f6172c0c452878db39dbb2a9787be36b368335d9b5031597c8d04f4a2cd43', 9, '46–47', 'Latn'), 8832: ('1552924', 'd2adff87e31f831facb44c2722d30cac90c8b6ad36803c19d433cc348215a9c7', 9, '48–49', 'Latn')})
PAGE_NOTES.update({8825: '14 physical rows; 12 local entries, Maynicz left4 right1 excluded.', 8826: '14 physical rows; 12 local entries, Maynicz left1,5 excluded. Page36 footer records dean visitation/certification dated 24 March 1865 (Cyrillic; signature uncertain).', 8827: '13 physical rows; 11 local children in 10 rows including female twins; Maynicz left4,5 right3 excluded. Right4 explicitly baptized by Latin-rite priest, inserted out of chronological order.', 8828: '14 local entries; right4 later death and burial marginal note, locality reading qualified.', 8829: '13 physical rows; 10 local entries; Maynicz left5 right4,6 excluded. End 1865 and start 1866.', 8830: '14 physical rows; 11 local entries, Maynicz left4,5 right7 excluded. Left2 explicitly baptized by Latin-rite priest.', 8831: '14 physical rows; 9 local entries, Maynicz left5,6 right1,4,5 excluded.', 8832: '15 physical rows; 9 local entries, Maynicz left2,3,4,6 right1,2 excluded. Ends 1866.'})
PAGES.update({8834: ('1553003', '39973e7c37498ee73a2ed3bd84e8d036efc6e0b1d49ff6e61d8b206cc82045c4', 11, '52–53', 'Latn'), 8835: ('1552948', '3ec94a2f499cfe1208d60688be1a43c6d45923ee691aa281ced3029db00dd472', 16, '54–55', 'Latn'), 8836: ('1553017', 'cb1dbe0046b933ece39c4eaadcd3f963b3c346f934d951aa8d967a8df96af6fe', 14, '56–57', 'Zyyy'), 8837: ('1552960', '18bb84503be941b04a7cda83d4150ad7238f1eac92555e8f96f22c6aa9dc776a', 12, '58–59', 'Cyrl'), 8838: ('1552911', 'c669c92dfd1ec8e6e7ecd95b4096f26c599bb8264f04dc022546319aa2ef5697', 15, '60–61', 'Cyrl')})
PAGE_NOTES.update({8834: '14 physical rows; 11 local entries, explicit Maynicz right3,5 excluded; left5 servant at Maynicz manor, house15 locality not explicit, retained for separate scope review; left3 explicit undated paternity acknowledgment.', 8835: '16 local entries; first entry has ambiguous month correction, no guessed exact date.', 8836: '15 physical rows; 14 local entries, Maynicz left4 excluded; Latin script through December1867 and Cyrillic from January1868; each row retains its script.', 8837: '16 physical rows; 12 local entries, Maynicz left4,5,6 right7 excluded; Cyrillic; two midwife as-above references explicitly resolved from preceding row.', 8838: '19 physical rows; 15 local entries, Maynicz right2,3,4,7 excluded; Cyrillic.'})
PAGES.update({8840: ('1552963', 'cd266106a509ef9903ec04fe4ad71d1cc2301a63efd7fe361d368dcb776378c6', 14, '64–65', 'Cyrl'), 8841: ('1552998', 'f9bd6302523ec0c3d9ab3ef0ae7fb6dc445e9ea22999258f29ac07f071f21556', 15, '66–67', 'Cyrl'), 8842: ('1553029', '40698d255cc7e6fd05ab74f7d6394d20f278a541fdb16a5b238fc14377b6f117', 6, '68 (left), inserted correspondence front (right)', 'Cyrl'), 8843: ('1553039', '12bb7bb67580d2d6f4be526ed5cb7bf190ce56e7c1360ff1a08e16577ce2bdf3', 7, 'inserted correspondence reverse (left), 69 (right)', 'Cyrl'), 8844: ('1552971', '60216cdcab6ececbe50db0de0b28b7b8ff13cd00bc8ad77a28d3c2d4a2af1934', 19, '70–71', 'Cyrl')})
PAGE_NOTES.update({8840: '16 physical rows; 14 local entries; Maynicz left2/right7 excluded; end 1868, start 1869. Separate undated acknowledgment on right1.', 8841: '18 physical rows; 15 local entries; Maynicz left7/right1,5 excluded.', 8842: '8 visible birth rows, 6 local, Maynicz left2/3 excluded. Right page69 covered by correspondence, indexed from 8843. Parish inspection note dated5 (17) June1869. Inserted letter linked to h15 birth.', 8843: '10 visible birth rows, 7 local, Maynicz right1,7,9 excluded. Left page68 covered by correspondence reverse, birth rows indexed from 8842. Parish correspondence continuation and commentary; right5 explicit undated acknowledgment.', 8844: '19 local birth rows, including left2 explicit undated acknowledgment and left3/7 and right7 mother-only births.'})
PAGES.update({8846: ('1552934', '3ef06b287990a746ac4a2eebf654033e93c55208d8b29b7cdf72272a88118115', 15, '72–73', 'Cyrl'), 8847: ('1552882', '7ec774c280cbea55afe64bcc49ea997643a9c27f965091c0d2b65b14d3b51a29', 18, '74–75', 'Cyrl'), 8848: ('1552925', 'd2cb0c311a8fde2bc7b70cc32806be327034b3e2dd62e91e0803c56c677024a8', 9, '76–77', 'Cyrl')})
PAGE_NOTES.update({8846: '15 local births; explicitly nonlocal rows omitted.', 8847: '18 local children in 16 rows; twins separated, left6/right8 Maynicz excluded.', 8848: '9 local births, left4/right2 Maynicz excluded. The separate 1870 fire memorial on p77 is indexed as a village fire event.'})
PAGES.update({8849: ('1552901', '14ea8d033ff1a1a75004dedece8443467eb717e2f63161c78fd95c91c80e173b', 15, '78–79', 'Cyrl'), 8850: ('1552987', 'd2afd7bdfc240a5a2db1468ac40dae52a70407d99332fc1e9d47fa0bfd21e467', 15, '80–81', 'Cyrl'), 8851: ('1553012', '4508d90bbc3bb628a6e4ce88d9dc6bb03e788a4a7637b2e71cf8e35bc6932438', 14, '82–83', 'Cyrl'), 8852: ('1552947', 'f4fbdfa0e620785f30fc2c5b4407da1f406994c9444604195a68fbc8c7324e34', 12, '84–85', 'Cyrl')})
PAGE_NOTES.update({8849: '15 local children in 14 local rows; left row 2 twins; right6/8 explicitly Maynicz excluded.', 8850: '15 local children; right5 explicitly Maynicz excluded; left7 explicit undated paternity acknowledgment with two witnesses.', 8851: '14 local children in 13 local rows, left5 explicitly Maynicz excluded; right1 twins; exact Baran ancestry at right3.', 8852: '12 local children in 11 local rows, left1/4/6 and right2/4 explicitly Maynicz excluded; right7 twins; left5 later house 261 alongside original 259.'})
PAGES.update({8854: ('1552969', 'f3245ab414819a62c6e0f16dbda3ebfcb963e4ca7ba743bd0462dcce2c9ec275', 14, '88–89', 'Cyrl'), 8855: ('1552946', '2b9e0bc57cf4c1c0910fd94f66b4090822d772e86802ef3b01490d5a1831c327', 12, '90–91', 'Cyrl'), 8856: ('1552922', '94b2cd8f579e5afa9e0e39d04d199a0e40395eb8271d58f135ac2c2ec44cf548', 14, '92–93', 'Cyrl'), 8857: ('1552914', 'a364eb82295507309939a8b8e5f9ee3085da83827c6f356c5120c8f0f6efbe72', 14, '94–95', 'Cyrl'), 8858: ('1552928', '8c9cf6c124deb81878ef39a914923bf05fcb7000ab32847ecfac448498dec831', 16, '96–97', 'Cyrl')})
PAGE_NOTES.update({8854: '14 local children in 13 physical rows including twins; left3/4 right6 explicitly Maynicz excluded; h45 and h37 two men named Andreas Lev with different named fathers.', 8855: '12 local children; left6/right7 Mainych excluded. End 1871, start 1872; p90 inspection note not a birth. Literal maternal phrase жена in left1 preserved, no assumed maternal grandparents.', 8856: '14 local children, left6/right6 expressly Mainych excluded. Mother-only right2/3. Right4 named Cyril Baran godfather.', 8857: '14 local children, left4/5 expressly Mainych excluded; left3 explicitly Voloshcha. h57 mother previous unmarried birth now married, no inferred parentage for older child.', 8858: '16 local children; left4 mother-only. Right2 house72 with later 272 notation. Right4 1872 Anna Baran distinct from 1863 same-name sister.'})
PAGES.update({8860: ('1552977', '64bc8049cce41735b3da50c66dd551309bbf2a6bbaa47509d16f268121fa861f', 10, '98–99', 'Cyrl'), 8862: ('1552994', '3b8859b0940dc0536f67bfeaf52e50ebb11e502045b70e159248cbf7875667bc', 12, '100–101', 'Cyrl'), 8863: ('1552943', 'a0d73f13ebfab151a7aa30c503f34b72bc278c310e8bf15dda83a33b3f83225d', 10, '102–103', 'Cyrl'), 8864: ('1552980', '5b370f277b12fbe01665d84072440dbae1afb5bc7cf740a765cd9ee485e58338', 10, '104–105', 'Cyrl'), 8866: ('1552989', 'c2808a3a41eeb1837bb0d5acfe662d4e9bebbfd30395038d3f18c3d21ec07cc1', 9, '108–109', 'Cyrl'), 8867: ('1552935', '55e688c1d65264d7424cda696520c740f213788c25979bb34cd385277a731dca', 9, '110–111', 'Cyrl')})
PAGE_NOTES.update({8860: '10 local births; explicitly nonlocal rows excluded.', 8862: '12 local births; right1 Mainych excluded.', 8863: '10 local births; left3/right2 Mainych excluded.', 8864: '10 local births; p104 separate 1873 fire memorial indexed, 12 named householders. Left4 alternate 278 retained separately.', 8866: '9 local children in eight local rows; left3,left6 twins,right5 Mainych excluded; right4 twins separate.', 8867: '9 local entries, right1/right2 Mainych excluded. First entry 1873 literal under 1874 heading, qualified normalization; left2 widow note and blank father.'})
PAGES.update({8869: ('1552923', '37afe87bdbe9444c54a1cc0b8aa00d532dd9d25978d60848e90aaa00b02bd735', 11, '112–113', 'Cyrl'), 8871: ('1552968', '105f3b317d92220201039a34b225b29f316b9241b910345bc8ac1a4838903eb2', 11, '114–115', 'Cyrl'), 8872: ('1552904', 'ac49e837a831bdd1f89183982704e2b066adf2835cb6e0606526f66f0d98ec03', 10, '116–117', 'Cyrl'), 8873: ('1552883', '7c96bcae27d276bcf4ce9c912912cd6061128d33db5ff9de7d3489e970005b05', 9, '118–119', 'Cyrl'), 8874: ('1552979', 'ae7cacac5a6ae3aaf0a4685d0480fdc807505ba7bb41ea8bd9f498985116b764', 10, '120–121', 'Cyrl'), 8875: ('1552990', '22c798a932ea2c6c1694bfe78bf73c73862e52d46ebab1647546860a7e8fbfa0', 11, '122–123', 'Cyrl'), 8877: ('1552918', 'de0906088b0c97853de6a1ada8939a7d749540e31f233478fb4fff7046eb5856', 11, '126–127', 'Cyrl'), 8878: ('1552897', '2a3f3888506d347469abd0c74dedc53490273f3c22b4a6a9c287f16d0d2142ee', 6, '128–129', 'Cyrl')})
PAGE_NOTES.update({8869: '11 local births; left5 Mainych excluded.', 8871: '11 local births; left1 Mainych excluded.', 8872: '10 local births; left4/7 and right4 Mainych excluded. End 1874 and start 1875.', 8873: '9 local births; left1/2 and right3 Mainych excluded.', 8874: '10 local births; right2/3 Mainych excluded.', 8875: '11 local births; left1 Mainych excluded.', 8877: '11 local births; right4 Mainych excluded.', 8878: '6 local births; left3/right2 Mainych excluded. End 1875; independent administrative circular on p129.'})
PAGES.update({8879: ('1553016', '66f2801899ae6261517269a5db5201fde0a1146dd52160a45a345f13d5bf32c1', 6, '130–131', 'Latn'), 8880: ('1553019', 'e0fb84a867ad8eb4f2c1a95464d9685375ad25857451289ca808038fcebf4e2f', 11, '132–133', 'Latn'), 8881: ('1552958', 'f65315ba393e804e45afbfadbfd69b631d0fa3dc67e22fd567a1d11e844512df', 12, '134–135', 'Latn'), 8882: ('1553023', '6d704eae2943e8557fadb24cd762d24ba5c6c3f9e0bfa80a1790e9ee9b85c873', 9, '136–137', 'Latn'), 8883: ('1552970', '9d0cc4ec47be47f7c0199e3e303187f1bcde10f1cbddce8c8f1b121583a2b70e', 6, '138–139', 'Latn'), 8884: ('1552954', '92b29a638f0e8c1090897a511ef37ff18b9010c1e42fd84336e9b8f6bddf159c', 11, '140–141', 'Latn'), 8885: ('1552926', 'c94a0b5b0ab4267ac78e6d18515b8978acffaa46f75943933d23f8d23bdbe573', 10, '142–143', 'Latn')})
PAGE_NOTES.update({8879: 'Six local births; left2/3/4 right1/2 Mainych excluded; transition to Latin after separate priest commentary p130.', 8880: 'Eleven local births; right3 Mainych excluded.', 8881: 'Twelve local children, twins distinct; left5 Mainych excluded; right5 year 1875 literal amid 1876.', 8882: 'Nine local births; left3/right3 Mainych excluded; land commission memorial starts p137.', 8883: 'Six local births; left1/right4 Mainych excluded; land commission memorial continues p138.', 8884: 'Eleven local births; left1 Mainych excluded.', 8885: 'Ten local births; left2 Mainych excluded; end 1876 and start 1877.'})
PAGES.update({8886: ('1552967', 'cdb185a25a76f1c9f0d6bc6c5ece075f5c021dae18aa9ca445a6c806482cc426', 8, '144–145', 'Latn'), 8887: ('1552936', '72c980d670a81539eebf6d942dcd1477f92d6b8dbe3538f36ec8b3986ebfd434', 11, '146–147', 'Latn'), 8888: ('1552991', '4ca7d6fc6f63bf43735b6df1f9ec44425e962f283184197f4fcbf29aec7249ae', 11, '148–149', 'Latn'), 8889: ('1552940', 'ac07a6d6de4aeb84d729e3f69c0f3a7cdb2b2828814cc97dfa29e6be13a44648', 10, '150–151', 'Latn'), 8890: ('1552951', '7b9af6a418c7fafab96652e1805575a150d4d44d19ea184f8c6553f4def3c87a', 6, '152 and loose leaf', 'Latn'), 8892: ('1553022', '1976fd88197fbb7b9b04c321e9d8d7dba83dde6c141bb694133e7ab1ed802830', 5, '153 (left reverse of loose leaf)', 'Latn'), 8894: ('1552930', 'f6170f969e4b72f5767b7db242b07a0c220cbee6e912fdea063cde55b1ffdc6c', 12, '154–155', 'Latn')})
PAGE_NOTES.update({8886: 'Eight local births; left3/6 and right1/3 Mainych excluded.', 8887: 'Eleven local births; right1 Mainych excluded; Matrona h206 has later crossreference p199.', 8888: 'Eleven local birth entries, including one unidentified female stillbirth; separate Cyrillic paternity acknowledgment at right1, inspection note p148.', 8889: 'Ten local children, left1/6 and right6 Mainych excluded, twins separate, one unidentified male stillbirth.', 8890: 'Six local births on p152; right loose leaf separately attests the same 8892 p153 baptism, no duplicate ceremony; left6 subsequent legitimation.', 8892: 'Five local birth rows p153; right6 Mainych excluded; first birth independently attested on loose leaf at image8890.', 8894: 'Twelve local births, left7 Mainych excluded; end 1877 and first 1878 entries.'})
PAGES.update({8896: ('1553000', '5af21d84a54ddc790011163296b79ef383a3e1175f6747f5be35abc18fe4a3eb', 9, '156–157', 'Latn'), 8897: ('1552909', '32853d1a51128fc4afb0634e8880fb4ace8eca3927c94776b08540dc625438da', 10, '158–159', 'Latn'), 8898: ('1552974', '8802d602dc18ceddb052886715393ebe6ce1065214fc00ff9614a854e43513f8', 10, '160–161', 'Latn'), 8900: ('1553027', '4e1000ce043904c7d004c5cbffc93df1a4f0e968fb12d67274bd33520b3c2d9e', 12, '162–163', 'Latn'), 8901: ('1552955', 'dd10a7e9d5b67b88134e0ae3eac5fc8d5cb8cfb6a1de0ab1c9a2e9c2e95ab6f3', 9, '164–165', 'Latn'), 8902: ('1552985', 'd8c317faf26692a65ae8ef59602b5c513ef1181ba0bb1608ad5511301e215d2d', 13, '166–167', 'Latn'), 8903: ('1552944', 'fb9897fe1aa2f4df5a45e8a84a4c5d7defca9ccc41735fe1e2f519609b66fb61', 9, '168–169', 'Latn'), 8904: ('1552921', '2527a5fb6662a60cc9a19e4b3183ddfb5b502172c9db83817980a69e8177ff55', 9, '170–171', 'Latn'), 8905: ('1552942', '89ced5ecd97b316530cde16ff2594a15357080e21dc8b6c8d34fb75882f7d321', 12, '172–173', 'Latn'), 8906: ('1552964', '453f9e0554fffa3f9e2491b3c25750bc1a2a59e216299779b03197e9545564e1', 11, '174–175', 'Latn'), 8907: ('1553021', 'b33cfc6e6a5674b25307cc5a9d1bec46da3b039e4b190bdc657f837a23d0a1c0', 10, '176–177', 'Latn')})
PAGE_NOTES.update({8896: 'Nine local births; right rows 2,3,5 Mainych excluded.', 8897: 'Ten local births; separate same-name Necypor spouses and grandparents.', 8898: 'Ten local birth entries including one unnamed male stillbirth; Mainych excluded; image8899 duplicates this spread.', 8900: 'Twelve local births; Photinia explicitly annotated vulgo Christina.', 8901: 'Nine local births, end1878 and start1879.', 8902: 'Thirteen local births; opposite-sex twins separate; Helena birth and later baptism explicitly dated.', 8903: 'Nine local births; nonlocal rows excluded.', 8904: 'Nine local births; distinct children at house106, h46 family context preserved.', 8905: 'Twelve local births including twins with distinct fates; nonlocal row excluded.', 8906: 'Eleven local births; left row3 Mainych excluded.', 8907: 'Ten local births, end1879 and start1880; inspection on p177 separately indexed.'})
PAGES.update({8908: ('1553028', 'fa91fec250843be7ee4e4a29b32e2e51e5ba57c9c7ddd292f42009b14ee87280', 10, '178–179', 'Latn'), 8909: ('1552984', 'b4307484c510f59d7ec86c663cc345733b91368110264a6736af6094160edc6b', 10, '180–181', 'Latn'), 8910: ('1553014', 'a4d39e3b2786140103c3754abbd4651910f1fd407065a43d399648f62cdfc90b', 10, '182–183', 'Latn'), 8911: ('1552939', '77d2f411276eb533e69d0c6b1d627151390fc2b5dda34cf47b730ac4c9bff21e', 10, '184–185', 'Latn'), 8912: ('1553013', '49ec992c647b3d01d20f78e884f3b001e2f1fb5106fd55ea8ae30b738705701a', 10, '186–187', 'Latn'), 8913: ('1552879', 'f33764070258f4fd75e61c62c099bc8adb1c3712503e0c566106ff708a9e0149', 10, '188–189', 'Latn'), 8914: ('1552885', '5d4aac46b33ee05b2265596c13904dbab20a873647ecd3a0415f55349b2b0655', 10, '190–191', 'Latn'), 8915: ('1552881', '39d2f9c7e8ad230ee9e077e4df1aa442b2b191ff077b6335a6d31801d0adfa28', 12, '192–193', 'Latn')})
PAGE_NOTES.update({8908: 'Ten local births; two explicitly Mainych entries excluded.', 8909: 'Ten local births; Mainych rows left1 and right2 excluded.', 8910: 'Ten local births; right rows1 and6 Mainych excluded; house 203 corrected from 73, both retained.', 8911: 'Ten local births including final 1880 entries and early 1881; Mainych left3/right4 excluded; explicit Basilius Baran h59 baptism.', 8912: 'Ten local birth entries, two Mainych rows excluded, female stillbirth no baptism.', 8913: 'Ten local births; two Mainych rows excluded.', 8914: 'Ten local births; two Mainych rows excluded.', 8915: 'Twelve local births, year 1881 ends and 1882 begins; German emigration annotation distinct from certificate dates.'})
PAGES.update({8916: ('1552949', '13fd062f502059d28c46eac233529aa20b2264753371aa0222d1a8a2c6b4cf12', 12, '194–195', 'Latn'), 8917: ('1552903', '2ce507e405daf28b8916c78b13e4ed2232f4ac7b3afba39a228a46421d2ed985', 12, '196–197', 'Latn'), 8918: ('1552945', '82c4cdb6605f6aa3aba446dfdbb7e812d5446f3dd893af9dc193b41d3193c8f1', 12, '198–199', 'Latn'), 8919: ('1552952', '066e18e49d99e9bcbb962eeb935395e3ecc5dc83a60f3e4f7b757401cf6bceb7', 7, '200 and loose signed attestation', 'Latn'), 8920: ('1552927', '8cc13633b8221123e98f16519043f3d610b178f8ef914f5b13639efb7ae0bf98', 6, '201 (reverse of loose leaf on left)', 'Latn'), 8921: ('1553043', 'c6bd1545d15d82f0ae7be464d9c1e9f6ca113a1bc05093a16a158d16820456a0', 11, '202–203', 'Latn'), 8922: ('1552916', '2756a2520c5def48a3853220ab84013c68c47f816a86746f6e138ee0a1994a22', 12, '204–205', 'Latn'), 8923: ('1553033', 'c4a9b66d8904e038e33b74b5f7ba70e27ac4d2815a8121ee38c835f135a7f7c2', 12, '206–207', 'Latn'), 8924: ('1553007', 'bde7017fde4846c7eb7c89892ede9b2c2df6aae3bd8c8c79cf4aec9d1c5b68e4', 12, '208–209', 'Latn'), 8925: ('1552938', '23f5e2a8146e492d2d8644118992d5f70b3bbd9b03d1f9f9a46600c06913dc12', 12, '210–211', 'Latn'), 8926: ('1553002', 'bf68227c7bfcf71d7822fd99fd4c7490e0ad423748a86674588d44e33fecce5b', 12, '212–213', 'Latn')})
PAGE_NOTES.update({8916: 'Twelve local entries, undated emigration annotation.', 8917: 'Twelve local entries.', 8918: 'Twelve local-register entries, including one Vienna birth with later Voloshcha baptism.', 8919: 'Six ordinary local rows and one unique signed loose baptism/confirmation attestation; p201 covered.', 8920: 'Reverse of signed insertion covers already-indexed p200; six original entries on p201.', 8921: 'Eleven local entries and start of 1883; two male sponsors in one entry.', 8922: 'Twelve local entries; one later pencil house number.', 8923: 'Twelve local entries; name reuse distinct, undated emigration.', 8924: 'Twelve local entries; widow and unnamed father, Apollonia Pawluch family.', 8925: 'Twelve local entries; explicit godmother Apollonia wife of Onuphrius Pawluch.', 8926: 'Twelve local entries; end1883 and first 1884; widow and father blank.'})
PAGES.update({8927: ('1553035', '592418fdaebe2c9d3fd0e6a0df14fa6982b76cf270abc10ddff4abdeb4c2b3c4', 12, '214–215', 'Latn'), 8928: ('1552888', 'ad63d0bc451120307ef9d5c24b59b3ec6b0b23cbf49f6030cbbcb28a1a8ecd81', 8, '216 and loose signed emergency baptism attestation', 'Latn'), 8929: ('1552981', '6d7d550659519889d39c3c4a38ce81845e66360235a6658425d59d6fd3dcbb92', 6, '217 (reverse of loose leaf on left)', 'Latn'), 8930: ('1552907', '4a79a4c534bc8d347213e8e77a262ae378bef3e9aa9e4e5a1b032999236f0639', 12, '218–219', 'Latn'), 8931: ('1552880', 'f9f99ed0374a00463b9ae336abcad860d77dded54bae7e750b32e6f665336496', 11, '220–221', 'Latn'), 8932: ('1552972', '68a21910db5f27eec57d0edba928070e94c541e9d1acb31fba29d9aa1097dfe1', 12, '222–223', 'Latn'), 8933: ('1553031', '89d24ea798792796444301462affa473c319177c105951cd8e23ef4e30dfccad', 13, '224–225', 'Latn'), 8934: ('1552887', 'e10e287d69ee5a28c9b0ed34111ef2bec630cc7ed4d74dc0c105cdf3b0bada47', 12, '226–227', 'Latn'), 8935: ('1552982', 'd7bda49a235eabbe1ca848145a387ef5ad1ad18f4bae6cd1b1db20a269f824f4', 12, '228–229', 'Latn'), 8936: ('1552896', 'ef5d151e6af96f013db29efad8abdddf083a51c7a51aa1599027ef5ad7614816', 11, '230–231', 'Latn')})
PAGE_NOTES.update({8927: 'Twelve local births; one corrected given name illegible.', 8928: 'Local original p216 and unique signed 1891 Roman Catholic emergency baptism letter of 1884; no birth date stated for letter.', 8929: 'Six local entries on p217, reverse of signed insertion overlays already-indexed page.', 8930: 'Twelve local births, widow and distinct prior sibling.', 8931: 'Eleven local entries, one unnamed stillbirth and one explicit 1889 legitimation with father added later.', 8932: 'Twelve local births, later pencil house annotation and distinct parental couples.', 8933: 'Thirteen local births including distinct twins; competing maternal grandmother claim for Spodar couple.', 8934: 'Twelve local births; corroborated Lew–Matyk parent pairs and Bilinski–Lew parents of emergency baptism child.', 8935: 'Twelve local births, widow named with maternal grandparents and unnamed father; name reuse.', 8936: 'Eleven local entries, year boundary, distinct qualified blacksmith father.'})
PAGES.update({8937: ('1553001', 'ec2fa346ec46fb179e3e5631d12553d1b12cfb6148325ca87245a4d80c9f21fe', 12, '232–233', 'Latn'), 8938: ('1552890', '44bab22b4661bcef89a92636832c1fe801fb336df9ae922b50e35bd4aae1a39e', 12, '234–235', 'Latn'), 8939: ('1552932', 'dcdea091e0d8190182b65acee1b34c1b1b275e9c6b799bfdfd035ee9114107f5', 12, '236–237', 'Latn'), 8940: ('1552929', '08e2edce38c800cbf05389037e1ba60b2b8c73127926a8817d8ea64e14a38a72', 12, '238–239', 'Latn'), 8941: ('1552992', '7735f3a4a8f7e25727ee3d5f68887738df0c8a6cf0c620ef83329468785cbebf', 11, '240–241', 'Latn'), 8943: ('1552965', '345da3b0895527bd5959a6d3f63ad66b350a36d96e788ca392778b104135d511', 7, '242 and loose signed attestation', 'Latn'), 8945: ('1552908', '842d98e0bcaa7a6e578a498c3f82af3c875ad3cd5171207e4903ea33034af349', 6, '243 (reverse of loose leaf on left)', 'Latn'), 8946: ('1552915', 'cfb859734d0db01f26169f99b6f3652bfff0e28634723172a3408db375d42894', 12, '244–245', 'Latn'), 8947: ('1552986', '1bd90bc2380623cb0b15499cc5a95422a165b2d79ae46c95f11329ff2b88497e', 12, '246–247', 'Latn')})
PAGE_NOTES.update({8937: 'Twelve local entries; original and later house numbers separately recorded.', 8938: 'Twelve local entries, mother-only birth and distinct families.', 8939: 'Twelve local births, corrected maternal grandfather and source-specific certificate annotations.', 8940: 'Twelve local births, year boundary 1886–1887.', 8941: 'Eleven local entries and separate deanery inspection.', 8943: 'Six local birth entries on p242 plus unique 1896 signed Roman Catholic attestation of 1887 birth and later legitimation and acknowledgment.', 8945: 'Six local births on p243; reverse of signed insertion covers p242, not a second birth source.', 8946: 'Twelve local births with blacksmith father explicit, distinct source grandmother claims.', 8947: 'Twelve local births and final 1887 entries, crossed-out corrected mother name and later house annotation.'})
PAGES.update({8948: ('1553005', 'f5eceb19ceae7996cc63efa674d438def37a6ec7f11db297502c7ecb449c5a83', 11, '248–249', 'Latn'), 8949: ('1552891', 'f7461acc2b4581df2980da5f4b895813d1aa99a4c7b886321f22c07e10038548', 12, '250–251', 'Latn'), 8950: ('1552953', 'e211c3e251f40831eeb8f59f9914e1c79f83c9122d353f6505198a391b06c537', 12, '252–253', 'Latn'), 8951: ('1552937', 'a83fed7dbcf6967ff1304ee7afcbb692ec0a5e8a0427078378b27e428554a773', 12, '254–255', 'Latn'), 8952: ('1553020', 'c915b0bb4ed8f93296c94f2c1581e1912282df128495239244f6d3210215c839', 12, '256–257', 'Latn'), 8953: ('1552895', '284af646a2a136769e79cffe0353d866b110d5a0d872dfeaf81a9e235fdf94f9', 13, '258–259', 'Latn'), 8954: ('1552906', '156f3708d441aa071060600d0066e137a0105a358187459b5d3da279e6cf0fa4', 12, '260–261', 'Latn'), 8955: ('1552959', 'e8ecf34dd6d2a633597d562b4d797d7280b88eafa3c2467d1487a274c5740f6b', 11, '262–263', 'Latn'), 8957: ('1552917', 'cae488363247a46e87393a00fb176caf33785ea88121862da3b0084e8eb40276', 12, '264–265', 'Latn'), 8959: ('1552997', '40109cfd46bcd09d170cb067ecdc152852e35e8cf64f71a188354e6f309c131f', 3, '266–267', 'Latn')})
PAGE_NOTES.update({8948: '11 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8949: '12 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8950: '12 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8951: '12 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8952: '12 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8953: '13 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8954: '12 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8955: '11 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained. Deanery inspection notation between rows 25 and 26 indexed separately.', 8957: '12 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained.', 8959: '3 original birth entries matched to extant 1888–1889 annual copies; independent source claims retained. First three 1889 rows only; 1890 rows indexed in next batch.'})
NON_RECORDS={8804: ('1552996', '49118cfd6a79699f2fe5a6396851b1f0ed30a30616e0e9339b568c10869d119a', 'Archival cover; no birth entries.'), 8805: ('1552962', 'aa425d749ba3d6350e13cd37f7bf8238eff462e21ab7bdddd1cf61b9a1c3b8cd', 'Administrative/title leaf; no birth entries.'), 8815: ('1552878', '1d6cb2e72e2133968247b6d4a07d25aa83982e046a1cc632db11f3a810925d16', 'Archive explicitly marks documents intentionally repeated; duplicate pp16–17, indexed as image8814.'), 8817: ('1552956', 'd3f31b4dea3cf64132f8a0178a234f3a0bc82dffd03b4386bc5a363f5693fbaa', 'Archive explicitly marks documents intentionally repeated; duplicate pp18–19, indexed as image8816.')}
NON_RECORDS.update({8845: ('1553015', 'ca42ba21647c4df17fa0947c5a396a81c239d0fc5b209d45f4e642dfd2e82e27', 'Archive explicitly marks documents intentionally repeated; duplicate pp70–71, indexed as image8844.')})
NON_RECORDS.update({8859: ('1553011', 'd8f1d778e49eceaa752b616228e3bbc780f6aca8d94de1d279f11edb5a147093', 'Archive explicitly marks documents intentionally repeated; duplicate pp96–97 indexed as 8858.')})
NON_RECORDS.update({8861: ('1552902', '0b6d69a171f8165db7cb4f572f9614c864c1e430155bec93441ae239b511c717', 'Archive explicitly marks documents intentionally repeated; duplicate pp98–99 indexed as 8860.'), 8868: ('1553032', 'e87addf4a131c7298b88ee925c6e8e7a11f7ba0beb6ab40d1fe80997b0d80602', 'Archive explicitly marks documents intentionally repeated; duplicate pp110–111 indexed as 8867.')})
NON_RECORDS.update({8870: ('1552900', 'bea2df355aeb4c5a9964269ddf97557ffaef5dbd8e4ef52b3242b80d440e2c86', 'Archive explicitly marks documents intentionally repeated; duplicate pp112–113 indexed as 8869.')})
NON_RECORDS.update({8891: ('1552941', 'b0e54c56234236fac78e440cfb4ed74dd4c421c80c452c910a7aab226457b07f', 'Archive explicitly marks documents intentionally repeated; duplicate of image 8890.'), 8893: ('1552898', '0891f0c2e5976160ae0cc3d8ede51b75794bc0ee927b9a48213704cca339c6c1', 'Archive explicitly marks documents intentionally repeated; duplicate of image 8892.')})
NON_RECORDS.update({8899: ('1552919', '0d12a7ab4a0db37c833f5065fc5d03cb6ea0d6deb8990552ec8740e9c72a78d1', 'Refilmed duplicate of image8898, pp160–161; same entries and dates visually verified.')})
NON_RECORDS.update({8895: ('1553024', '13246411411e539195c1d419c8b8f04d66ecc4b0a2e956b6572e9f300c1c5997', 'Archive explicitly marks documents intentionally repeated; duplicate pp154–155 indexed as image8894.')})
NON_RECORDS.update({8942: ('1553025', '29b5fc77c3ff7fd0020f71a20157f3aad424e0cdb748260780351afa43424acb', 'Duplicate photograph of pp240–241, indexed on image8941; no distinct row.'), 8944: ('1552993', 'ff11a3dd86570822decf3a935c957d12f6ddbf7e558313b78adeb744f87d68ae', 'Duplicate photograph of p242 and unique signed letter on image8943; no distinct row.')})

NON_RECORDS.update({8956: ('1552978', 'f0642b8b817fe604dd5a59df328ed56549b1e8c52462eb1aa2854359cb986405', 'Explicit intentionally repeated duplicate photograph of image 8955.'), 8958: ('1552961', '344c09a27c67d873cb416949250f9723aaaa8d78beca19082f5d06a3840df668', 'Explicit intentionally repeated duplicate photograph of image 8957.')})

def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-original-6360:'+x))
# Explicitly known historical forms, not a translation of verbless kin assertions.
GIVEN={}
for names,canonical in [
('Іоаннъ Іоанна Йоаннъ','Іван'),('Кірило Кірила','Кирило'),('Калиникъ','Калиник'),('Григорій Григорія','Григорій'),('Пелагіи Пелагія Пелагіи','Пелагія'),('Параскевія Параскевіи Параскевіи','Параскева'),('Евстахій Евстахія','Євстахій'),('Василій Василія','Василь'),('Марія Маріи','Марія'),('Анна Анны','Анна'),('Анастасія Анастасіи','Анастасія'),('Алексей Алексея','Олексій'),('Теодоръ Теодора Ѳеодоръ Ѳеодора Феодоръ Феодора','Федір'),('Константинъ Константина','Костянтин'),('Елисаветы Елисавета','Єлизавета'),('Емилианна','Еміліанна'),('Емилианъ','Еміліан'),('Петръ Петра','Петро'),('Панталемонъ Панталемона Пантелеймона Пантелеймонъ','Пантелеймон'),('Францишка Францишки Франциска','Франциска'),('Францишекъ Францѣшекъ','Франциск'),('Михаилъ Михаила','Михайло'),('Симеонъ Симеона','Симеон'),('Даніилъ Даніила Даніила','Данило'),('Евдокія Евдокіи','Євдокія'),('Юліанна Юліанны','Юліанна'),('Февроніи Февронія','Февронія'),('Катарина Катерина Катарины','Катерина'),('Андрей Андрея','Андрій'),('Николай Николая','Микола'),('Никита Никиты','Микита'),('Илія Иліи','Ілля'),('Ирина Ирины','Ірина'),('Агафія Агафіи','Агафія'),('Ксенія Ксеніи','Ксенія'),('Яковъ Якова','Яків'),('Игнатій Игнатія','Ігнатій'),('Ісидоръ Исидора Ісидора','Ісидор'),('Лаврентій Лаврентія','Лаврентій'),('Стефанъ Стефана','Степан'),('Меланія Меланіи','Меланія'),('Даміанъ','Даміан'),('Дамiана Даміана','Даміан'),('Софія Софіи','Софія'),('Татіанна Татіанны','Тетяна'),('Магдалина Магдалины','Магдалина'),('Луки Лука','Лука'),('Антоній Антонія','Антоній'),('Росалія Розалія','Розалія'),('Теодосія','Теодосія'),('Елена Елены','Олена'),('Павла Павелъ','Павло'),('Борисъ','Борис'),('Наталія','Наталія'),('Онуфрій Онуфрія','Онуфрій'),('Гавриилъ','Гавриїл'),('Космы Косма','Косма'),('Адама','Адам'),('Марта Марты','Марта'),('Параскевіи','Параскева'),('Христини','Христина'),('Варвары','Варвара'),('Венедикта Венедиктъ','Венедикт'),('Іосифа Іосифъ','Йосип'),('Іоакима','Яким'),('Филита','Філіт'),('Агнишки','Агнеса'),('Дмитро','Дмитро'),('Максимъ','Максим'),('Людвикъ','Людвік'),('Мацей Мацея','Мацей'),('Харитина','Харитина'),('Мартинъ','Мартин'),('Іона','Йона'),('Евфемія','Євфимія')]:
 for n in names.split():GIVEN[n]=canonical
# Specific surname forms encountered in the register. Unknown or uncertain
# surname stays source-literal until reviewed instead of fabricating a norm.
SUR={}
for variants,canonical in [
('Нечипоръ Нечипора','Нечипор'),('Баранъ Барана','Баран'),('Тершакъ Тершака','Тершак'),('Пинчакъ Пинчака','Пинчак'),('Грущакъ Грущака','Грущак'),('Рыбель Рыбля','Рибель'),('Матикъ Матика','Матик'),('Маликъ Малика','Малик'),('Чайка Чайкова','Чайка'),('Каламонъ','Каламон'),('Стебельского Стебельской Стебельскій Стебельска Стебельскихъ','Стебельський'),('Билинскій Билинского Билинскому','Білинський'),('Павлюхъ Павлюха','Павлюх'),('Левъ Льва','Лев'),('Федека Федеки','Федека'),('Ступницкій Ступницкого Ступницка','Ступницький'),('Евчиного Евчинъ','Євчин'),('Удякъ Удяка','Удяк'),('Терлецкого Терлецкій Терлецка','Терлецький'),('Копача Копачъ Копачова','Копач'),('Вознякъ Возняка','Возняк'),('Бокало Бокала','Бокало'),('Габрышъ Габрыша','Габриш'),('Костырка Костырки Костырчиха Костыркова','Костирка'),('Чередко Чередка','Чередко'),('Дудычъ Дудыча','Дудич'),('Бадецкого Бадецкій Бадецка','Бадецький'),('Кобыкъ Кобыка','Кобик'),('Шакалецъ','Шакалець'),('Мекитякъ Мекитяка','Мекитяк'),('Ивахового','Івахів'),('Кивацкого Кивацкимъ','Кивацький'),('Витрикушъ','Витрикуш'),('Гриникъ Гриника','Гриник'),('Мелько','Мелько'),('Пащукъ Пащука','Пащук'),('Галяка Галяки','Галяка'),('Штокало','Штокало'),('Сподаръ Сподара','Сподар'),('Крупачъ','Крупач'),('Лановый','Лановий'),('Береза Березы','Береза'),('Стойко','Стойко'),('Быкъ','Бик')]:
 for n in variants.split():SUR[n]=canonical
# Deterministic search transliteration, not a purported historical Latin name.
trans=dict(zip('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя', ['a','b','v','h','g','d','e','ie','zh','z','y','i','i','i','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','iu','ia']))
def latin(s):return ' '.join(''.join(trans.get(ch,ch) for ch in w.lower()).capitalize() for w in s.split())
def clean(raw):return [v.strip('.,:;+') for v in raw.split()]
def norm_cyr(raw,surname=None):
 t=clean(raw)
 if not t:return None
 g=GIVEN.get(t[0])
 if not g:return None
 sn=SUR.get(surname) if surname else None
 n=g+(' '+sn if sn else '')
 return n,latin(n)
def latin_surname(raw):
 t=clean(raw)
 if not t or '[?' in raw:return None
 return t[-1]
def cyr_surname(raw):
 t=clean(raw)
 if not t or '[?' in raw or 'незнаем' in raw:return None
 return t[-1]
def pair_surname(raw):
 t=clean(raw)
 return t[1] if len(t)>1 else None
def field(r,key,script):return r.get(key+('_literal' if script=='Cyrl' else ''),'')
def ingest_correspondence(c):
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-correspondence-8842-8843.json'
 if not path.exists():return
 story=json.loads(path.read_text())
 birthrid=uid(f'{story["child_image"]}:{story["child_row"]}')
 found=c.execute('SELECT person_id FROM observation WHERE source_record_id=? AND role=?',(birthrid,'child')).fetchall()
 assert len(found)==1,found
 child=found[0][0]
 oid_birth=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(birthrid,'child')).fetchone()[0]
 # Explicit source-backed surname Lew/Лев, historical given form Вячеславъ.
 # These are search aliases, not additional source observations.
 for kind,name,script,language,reason in [
  ('canonical_ukrainian','В’ячеслав Лев','Cyrl','uk','Normalized from historical Cyrillic child given name and explicitly named father surname.'),
  ('latin_alias','Viacheslav Lev','Latn','uk','Search transliteration of the Ukrainian normalized name.'),
  ('other_alias','Wenceslaus Lew','Latn','la','Latin rendering of the recorded given name and surname, not the literal Cyrillic record.')]:
  c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(birthrid+':story-alias:'+kind),child,oid_birth,name,script,language,kind,'proposed',reason))
 urls=[]
 for r in story['records']:
  img=r['image'];page=uid(f'page:{img}');rid=uid(f'{img}:{r["row"]}');eid=uid(rid+':'+r['kind'])
  url=c.execute('SELECT canonical_url FROM page WHERE id=?',(page,)).fetchone()[0];urls.append(url)
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,r['row'],r['kind'],r['excerpt'],r['script'],'qualified',r['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,r['kind'],r['date_literal'],r['date'],r['precision'],'Gregorian (assumed)',r['locality'],'Voloshcha (document subject)',None,rid))
  oid=uid(rid+':observation:subject')
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,child,'correspondence_subject',r['subject_literal'],r['script'],None,'Physical letter inserted next to the same named birth entry, specific date and parent evidence. Name or descriptive reference is not a new person or a new name alias.'))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'correspondence_subject'))
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'date_as_recorded',r['date_literal'],r['date'],'qualified',None))
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'transcription_coverage','Selected legible excerpts; ellipses denote omitted portions.',None,'qualified',None))
  c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[img][2]+1,page))
 note='Parish correspondence: Wenceslaus Lew was brought to the Roman Catholic church in Dublany for baptism on 12 May 1869. An inserted letter dated 22 June discusses a disputed birthplace, Kranzberg versus Voloshcha, and concludes Voloshcha. The local Greek Catholic priest added an emphatic commentary about the Concordia and the relationship between the Latin and Ruthenian rites. Both original documents are indexed separately on this person’s timeline, without duplicating the birth or baptism.'
 original=c.execute('SELECT notes FROM record WHERE id=?',(birthrid,)).fetchone()[0]
 if note not in original:c.execute('UPDATE record SET notes=? WHERE id=?',(original+'\n\n'+note,birthrid))
 for i,url in enumerate(urls,1):
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(birthrid,f'related_source_{i}',f'Parish correspondence, image {story["records"][i-1]["image"]}',url,'qualified','Related historical evidence, not a duplicate life event.'))

def ingest_fire(c,path):
 if not path.exists():return
 fire=json.loads(path.read_text());img=fire['image'];page=uid(f'page:{img}');row=f'p{fire["page"]} fire memorial';rid=uid(f'{img}:{row}');eid=uid(rid+':village_fire')
 count=len(fire['householders']);assert count=={8848:47,8864:12}[img]
 transcript='\n'.join([fire['heading'],fire['opening'],', '.join(f'{i}. {n}' for i,n in enumerate(fire['householders'],1)),fire['closing'],fire['written_date_literal'],fire['signature']])
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,row,'village_fire',transcript,'Cyrl','qualified',fire['note']))
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'village_fire',fire['event_date_literal'],fire['date_normalized'],'day',fire['calendar'],'Волоща','Voloshcha',None,rid))
 for key,val,norm in [('date_as_recorded',fire['event_date_literal'],fire['date_normalized']),('report_date',fire['written_date_literal'],fire.get('report_date_normalized','1870-06-20')),('reported_houses_burned',str(count),str(count)),('list_ordinal_explanation','Numbers are positions in the householders list, not property designations.',None)]:
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,key,val,norm,'qualified',None))
 for i,raw in enumerate(fire['householders'],1):
  key=f'householder:{i}';pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
  c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-30T00:00:00Z','provisional'))
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,'affected_householder',raw,'Cyrl',None,f'Named as affected householder, ordinal {i} of {count}. Not a house number. Identity unresolved unless independently corroborated.'))
  actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'affected_householder'))
  c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as_written'),actual,oid,raw,'Cyrl',None,'as_written','observed',None))
  # Do not discard patronymics or uncertain surnames in a normalized alias.
  tokens=clean(raw)
  if len(tokens)==2 and tokens[1] in SUR and (names:=norm_cyr(raw,tokens[1])):
   for val,sc,kind in [(names[0],'Cyrl','canonical_ukrainian'),(names[1],'Latn','latin_alias')]:
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,sc,'uk',kind,'proposed','Normalized or transliterated form, not original spelling.'))
 c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[img][2]+1,page))

def ingest_circular(c):
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-circular-8878.json'
 if not path.exists():return
 src=json.loads(path.read_text());img=src['image'];page=uid(f'page:{img}');row='p129 administrative circular';rid=uid(f'{img}:{row}');eid=uid(rid+':parish_administrative_circular')
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,row,'parish_administrative_circular','\n'.join(src['excerpts']),'Zyyy','qualified',src['note']))
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_administrative_circular',src['event_date_literal'],src['date_normalized'],'day','Gregorian (assumed)','Волоща','Voloshcha (register copy)',None,rid))
 for key,val,norm in [('cited_decision_date',src['event_date_literal'],src['date_normalized']),('transcription_coverage','Selected legible excerpts; ellipses indicate omitted text.',None)]:
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,key,val,norm,'qualified',None))
 c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[img][2]+1,page))

def ingest_historical_commentary(c):
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-commentary-8879.json'
 if path.exists():
  src=json.loads(path.read_text());img=src['image'];page=uid(f'page:{img}');row='p130 priest commentary';rid=uid(f'{img}:{row}');eid=uid(rid+':parish_commentary')
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,row,'parish_commentary','\n'.join(src['excerpts']),'Cyrl','qualified',src['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_commentary','Adjacent first Latin entry dated 2 Januarii 1876; commentary undated',src['context_date'],'contextual','Gregorian (assumed)','Волоща','Voloshcha',None,rid))
  for key,val,norm in [('context_date','Adjacent first Latin birth entry; not an independently stated date of writing',src['context_date']),('related_source','Administrative circular on p129',URL+'#file-1552897')]:c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,key,val,norm,'qualified',None))
  c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[img][2]+1,page))
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-land-commission-8882-8883.json'
 if not path.exists():return
 d=json.loads(path.read_text());p1,p2=d['pages'];r1=uid('8882:p137 land commission memorial');r2=uid('8883:p138 land commission continuation')
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(r1,uid('page:8882'),'p137 land commission memorial','land_commission',d['selected_original_excerpts'][0]+'\n'+'\n'.join(f"{m['ordinal']}. {m['as_written']} — {m['role_literal']}" for m in d['commission_members'][:9]),'Cyrl','qualified',d['summary']))
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(r2,uid('page:8883'),'p138 land commission continuation','parish_commentary','\n'.join(f"{m['ordinal']}. {m['as_written']} — {m['role_literal']}" for m in d['commission_members'][9:])+'\n'+'\n'.join(d['selected_original_excerpts'][1:]),'Cyrl','qualified',d['summary']))
 for r,other in [(r1,p2),(r2,p1)]:
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(r,'related_source',f"Continuation or preceding part, printed page {other['printed_page']}",other['source_uri'],'qualified','One two-page account, no duplicate commission event.'))
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(r,'transcription_coverage',d['review'],None,'qualified',None))
 date=d['date_normalized'];commission=uid(r1+':land_commission');loan=uid(r2+':reported_loan');sale=uid(r2+':reported_estate_sale')
 for eid,kind,literal,normalized,precision,calendar,r in [(commission,'land_commission',d['date_original'],date,'day','Dual Julian/Gregorian',r1),(loan,'reported_loan','Г. 1855','1855','year',None,r2),(sale,'reported_estate_sale','Г. 1875','1875','year',None,r2)]:
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,literal,normalized,precision,calendar,'Волоща','Voloshcha',None,r))
 def person(r,key,raw,role,alias,note,events):
  pid=uid(r+':person:'+key);oid=uid(r+':observation:'+key)
  c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-30T00:00:00Z','provisional'))
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,role,raw,'Cyrl',None,note));actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
  c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as_written'),actual,oid,raw,'Cyrl',None,'as_written','observed',None))
  if alias:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':latin_alias'),actual,oid,alias,'Latn',None,'latin_alias','proposed','Qualified normalized reading.'))
  cyrl={'lavr':'Лавр Нечипор','jakub':'Яків Діамантштайн','ksawery':'Ксаверій Брикман'}.get(key)
  if cyrl:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':canonical_ukrainian'),actual,oid,cyrl,'Cyrl','uk','canonical_ukrainian','proposed','Modern nominative reading; source literal retained.'))
  for event,erole in events:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(event,oid,erole))
 for m in d['commission_members']:
  n=m['ordinal'];r=r1 if n<=9 else r2;note=f"Ordinal {n}; {m['role_literal']}. Qualified transcription, no independent identity confirmation. "+m.get('note','')
  # An unreadable surname remains a cited role/ordinal, not an invented person.
  if not m['normalized']:
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(r,f'commission_member_{n}',m['as_written']+' — '+m['role_literal'],None,'uncertain',note));continue
  person(r,f'commission_member:{n}',m['as_written'],'commission_member',m['normalized'],note,[(commission,'commission_member')])
 person(r2,'lavr','Лавра Нечипора','reported_lender','Lavr Nechypor','Named by priest as local peasant; loan story only, no house or inferred kinship.',[(loan,'reported_lender')])
 person(r2,'jakub','Якову Діаментштайнови','estate_purchaser','Jakub Diamentstein','Priest reports arrival as leaseholder in 1855, loan for first barrel of liquor and purchase in 1875; not independently verified.',[(loan,'reported_borrower'),(sale,'estate_purchaser')])
 person(r2,'ksawery','Каверій Брикманъ [reading qualified]','estate_seller','Ksawery Brykman','Priest reports sale in 1875; name reading and estate extent qualified.',[(sale,'estate_seller')])
 for i in (8882,8883):c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[i][2]+1,uid(f'page:{i}')))

def ingest_1877_sources(c):
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-inspection-8888.json'
 if path.exists():
  d=json.loads(path.read_text());rid=uid('8888:'+d['row']);page=uid('page:8888');eid=uid(rid+':parish_register_inspection')
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,d['row'],'parish_register_inspection',d['literal'],'Cyrl','qualified',d['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_register_inspection','21° Іюнія (:3° Іюлія:) 1877',d['date_normalized'],'day','Dual Julian/Gregorian','Ортиничахъ','Ortynychi (inspection of Voloshcha register)',None,rid))
  c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[8888][2]+1,page))
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-inspection-8907.json'
 if path.exists():
  d=json.loads(path.read_text());rid=uid('8907:'+d['row']);page=uid('page:8907');eid=uid(rid+':parish_register_inspection')
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,d['row'],'parish_register_inspection',d['literal'],'Cyrl','qualified',d['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_register_inspection','28° Сѣчня (:9° Лютого:) 1880',d['date_normalized'],'day','Dual Julian/Gregorian','Волоща','Voloshcha',None,rid))
  c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[8907][2]+1,page))
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-inspection-8955.json'
 if path.exists():
  d=json.loads(path.read_text());rid=uid('8955:'+d['row']);page=uid('page:8955');eid=uid(rid+':parish_register_inspection')
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,d['row'],'parish_register_inspection',d['literal'],'Cyrl','qualified',d['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_register_inspection',d['literal'],'1889','year',None,'Волоща','Voloshcha',None,rid))
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-inspection-8941.json'
 if path.exists():
  d=json.loads(path.read_text());rid=uid('8941:'+d['row']);page=uid('page:8941');eid=uid(rid+':parish_register_inspection')
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,d['row'],'parish_register_inspection',d['literal'],'Cyrl','qualified',d['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_register_inspection','9/21 I 1887',d['date_normalized'],'day','Dual Julian/Gregorian',None,None,None,rid))
  c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[8941][2]+1,page))
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-inset-8890.json'
 if path.exists():
  d=json.loads(path.read_text());rid=uid('8890:loose signed baptism attestation');original=uid('8892:right row 1');source_page=uid('page:8890')
  tr=' | '.join(k+': '+str(d[k]) for k in ['child_literal','birth_original','baptism_original','house','locality','father','mother','paternal_grandfather','paternal_grandmother','maternal_grandfather','maternal_grandmother','godfather','godmother','midwife','officiant'])
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,source_page,'loose signed baptism attestation','parallel_baptism_attestation',tr,'Latn','qualified',d['note']))
  c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,original,'parallel_register_entry',d['note']))
  for k in ('birth_original','baptism_original','house','child_literal','father','mother','paternal_grandfather','paternal_grandmother','maternal_grandfather','maternal_grandmother','godfather','godmother','midwife','officiant'):
   norm=d.get(k.replace('_original','_normalized')) if k.endswith('_original') else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,d[k],norm,'qualified',None))
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(original,'related_source_signed_attestation','Loose signed baptism attestation, image 8890',d['source_uri'],'qualified',d['note']))
  c.execute('UPDATE page SET expected_rows=? WHERE id=?',(PAGES[8890][2]+1,source_page))
 path=BASE/'transcriptions'/'gazeta-lwowska-1873-222-p7-voloshcha.json'
 if not path.exists():return
 d=json.loads(path.read_text());sid=uid('gazeta-lwowska-1873-222');page=uid('gazeta-lwowska-1873-222-p7');rid=uid('gazeta-lwowska-1873-222-p7-brueckman');eid=uid(rid+':landholding_voter_roll')
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'Gazeta Lwowska 1873 nr.222',d['source_title'],d['source_uri'].split('#')[0],None,'original','Latn','Official electoral list in a contemporary public newspaper; scan remains at contributing library.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(page,sid,'Printed p7, column 4',d['source_uri'],None,'partial',1,'Only directly relevant Voloshcha entry indexed; no redistribution of scan.'))
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,d['row_locator'],'landholding_voter_roll',d['name_as_written']+'; '+d['locality_as_written']+'.','Latn','clear',d['note']))
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,d['event_type'],d['date_normalized'],d['date_normalized'],'day','Gregorian',d['locality_as_written'],'Voloshcha',None,rid))
 pid=uid(rid+':person:landholder');oid=uid(rid+':observation:landholder');c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)', (pid,'2026-12-30T00:00:00Z','provisional'));c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,'landholding_voter',d['name_as_written'],'Latn',None,'Named as qualified large-estate voter for Wołoszcza; no parcel identification.'));actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
 c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'landholding_voter'))
 for key,val,sc,kind,status in [('as_written',d['name_as_written'],'Latn','as_written','observed'),('latin_alias','Franciszek Xawery Brückman','Latn','latin_alias','proposed'),('canonical_ukrainian','Францішек Ксаверій Брюкман','Cyrl','canonical_ukrainian','proposed')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+key),actual,oid,val,sc,None,kind,status,None))
 c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'related_source_1876_priest_account','1876 parish account of reported 1875 sale',URL+'#file-1552970','qualified','Independent name and estate association corroboration; not proof of later sale.'))

 path=BASE/'transcriptions'/'gazeta-lwowska-1872-198-p1158-voloshcha.json'
 if path.exists():
  d=json.loads(path.read_text());sid=uid('gazeta-lwowska-1872-198');page=uid('gazeta-lwowska-1872-198-p1158');rid=uid('gazeta-lwowska-1872-198-p1158-brueckmann');eid=uid(rid+':landholding_voter_roll')
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'Gazeta Lwowska 1872 nr.198',d['source_title'],d['source_uri'].split('#')[0],None,'original','Latn','Official electoral list in a contemporary public newspaper; scan remains at contributing library.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(page,sid,'Printed p1158, columns 3–4',d['source_uri'],None,'partial',1,'Only directly relevant Voloshcha entry indexed; no redistribution of scan.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,d['row_locator'],'landholding_voter_roll',d['name_as_written']+'; '+d['locality_as_written']+'.','Latn','clear',d['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,d['event_type'],d['date_normalized'],d['date_normalized'],'day','Gregorian',d['locality_as_written'],'Voloshcha',None,rid))
  pid=uid(rid+':person:landholder');oid=uid(rid+':observation:landholder');c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)', (pid,'2026-12-30T00:00:00Z','provisional'));c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,'landholding_voter',d['name_as_written'],'Latn',None,'Named as qualified large-estate voter for Wołoszcza; no parcel identification.'));actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'landholding_voter'))
  for key,val,sc,kind,status in [('as_written',d['name_as_written'],'Latn','as_written','observed'),('latin_alias','Katarzyna Brückmann','Latn','latin_alias','proposed'),('canonical_ukrainian','Катажина Брюкманн','Cyrl','canonical_ukrainian','proposed')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+key),actual,oid,val,sc,None,kind,status,None))

def ingest():
 c=sqlite3.connect(BASE/'voloshcha.sqlite');c.execute('pragma foreign_keys=on')
 sid=uid('source')
 from original_birth_comparisons import compare,load_mapping
 from ingest_births import uid as copy_uid
 mapping=load_mapping(BASE/'original6360_comparison_map.tsv')
 from original6360_death_annotations import add as add_death_annotation,load_annotations
 annotations=load_annotations()
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Original Greek Catholic parish birth register, Voloshcha, catalog 1861–1891; partial index',URL,None,'original','Zyyy','Transcriptions and source URLs only; original scans not republished.'))
 c.execute("UPDATE source SET title=? WHERE id=?",('Original Greek Catholic parish birth register, Voloshcha, catalog 1861–1891; partial index',sid))
 for img,(anchor,sha,note) in NON_RECORDS.items():
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid(f'page:{img}'),sid,f'Image {img}',URL+'#file-'+anchor,sha,'non_record',0,note))
 for img,(anchor,sha,n,pages,page_script) in PAGES.items():
  script=page_script
  path=BASE/'transcriptions'/f'tsdial-201-4a-6360-births-img{img}.tsv'
  if not path.exists():continue
  rows=list(csv.DictReader(path.open(),delimiter='\t'));assert len(rows)==n
  page=uid(f'page:{img}');link=URL+'#file-'+anchor
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(page,sid,f'Image {img}',link,sha,'transcribed',n,f'Selected complete original spread, printed pages {pages}; {n} children, twins separate. Exact source script {script}.'))
  if img in PAGE_NOTES:
   c.execute('UPDATE page SET expected_rows=?,notes=?,status=? WHERE id=?',(n,'Printed pages '+pages+'; '+PAGE_NOTES[img], 'partial' if img in (8806,8807,8959) and (img!=8959 or n==3) else 'transcribed',page))
  for r in rows:
   script=r.get("row_script") or page_script
   assert script in ("Cyrl","Latn"), (img,r["row"],script)
   if (img,r['row']) in mapping:
    rid=uid(f'{img}:{r["row"]}')
    target=compare(c,r,img,page,rid,link,uid,person_name,mapping,copy_uid=copy_uid,source_archive='TsDIAL 201/4a/6360')
    add_death_annotation(c,r,img,page,rid,link,uid,target,annotations.get((img,r['row'])))
    continue
   rid=uid(f'{img}:{r["row"]}');note=r.get('notes','');local='Mainych' if 'Mainych' in note or 'Майнчъ' in note else 'Voloshcha'
   # 1871 h3/h28 etc are explicitly Mainych; register otherwise Voloshcha.
   raw={k:v for k,v in r.items() if k not in ('notes','source_uri','image','row','birth_normalized','baptism_normalized','printed_page')}
   if page_script=='Zyyy':
    counterpart_keys=('child','religion','legitimacy','father','mother','sponsor_1','sponsor_2','midwife','paternal_grandfather','paternal_grandmother','maternal_grandfather','maternal_grandmother','baptizing_priest')
    for k in counterpart_keys:
     raw.pop(k if script=='Cyrl' else k+'_literal',None)
   transcript=' | '.join(k+': '+(v or '[blank]') for k,v in raw.items())
   c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,r['row'],'birth_and_baptism',transcript,script,'qualified' if '[?' in transcript or '[?' in note else 'clear',note))
   if img in (8860,8862,8863,8864,8866,8867):
    c.execute('UPDATE record SET notes=?, confidence=? WHERE id=?',(note,'qualified' if '[?' in transcript or '[?' in note else 'clear',rid))
   for k,v in raw.items():
    value_norm=r['birth_normalized'] if k=='birth_literal' else r['baptism_normalized'] if k=='baptism_literal' else None
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,value_norm,'blank' if not v else 'qualified' if '[?' in v or (img==8867 and r['row']=='left row 1' and k in ('birth_literal','baptism_literal')) else 'clear',None))
   events={k:uid(rid+':'+k) for k in ('birth','baptism')}
   new=img in PAGE_NOTES
   is_jewish=new and r.get('religion')=='Israelita'
   stillbirth=new and r.get('birth_outcome')=='stillbirth'
   no_rite=new and (stillbirth or is_jewish or (img==8806 and r['row']=='right row 1') or (img==8807 and r['row']=='left row 1'))
   if no_rite:events.pop('baptism',None)
   ack=new and (bool(r.get('acknowledgment_literal')) or (img,r['row'])==(8943,'loose signed legitimation attestation'))
   legitimated=new and (img,r['row']) in {(8890,'left row 6'),(8931,'right row 4'),(8943,'loose signed legitimation attestation')}
   if legitimated:events['legitimation']=uid(rid+':legitimation')
   if ack:events['paternity_acknowledgment']=uid(uid(f'{img}:right row 4 twin 1')+':paternity_acknowledgment') if img==8821 else uid(rid+':paternity_acknowledgment')
   if no_rite:c.execute('UPDATE record SET record_type=? WHERE id=?',('stillbirth' if stillbirth else 'birth' if is_jewish else 'birth_attestation',rid))
   if img==8888 and r['row']=='right row 1':c.execute("UPDATE record SET source_script='Zyyy' WHERE id=?",(rid,))
   if new and ('qualified' in note or '[' in transcript or 'damaged' in note):c.execute("UPDATE record SET confidence='qualified' WHERE id=?",(rid,))
   for k,eid in events.items():
    d=(('1889-02-24' if (img,r['row'])==(8931,'right row 4') else '1890-11-09' if (img,r['row'])==(8943,'loose signed legitimation attestation') else None) if k=='legitimation' else ('1896-11-16' if (img,r['row'])==(8943,'loose signed legitimation attestation') else r.get('acknowledgment_normalized')) if k=='paternity_acknowledgment' else r[k+'_normalized']) or None;literal=(r.get('paternity_note') if k=='legitimation' else ('die 16a novembris 1896 declaravit se esse patrem naturalem huius prolis' if (img,r['row'])==(8943,'loose signed legitimation attestation') else r.get('acknowledgment_literal')) if k=='paternity_acknowledgment' else r[k+'_literal']) or None
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,k,literal,d,{4:'year',7:'month',10:'day'}.get(len(d),'unknown') if d else 'unknown','Gregorian (assumed)' if d else None,r.get('locality_literal') or local+' (register locality)',local,(r['house'] or None) if k=='birth' else None,rid))
   if img==8918 and r['row']=='right row 5':
    c.execute("UPDATE event SET locality_original='Vienna',locality_normalized='Vienna',house_number_original=NULL WHERE id=?",(events['birth'],))
    c.execute("UPDATE event SET locality_original='Voloshcha (register locality)',locality_normalized='Voloshcha',house_number_original='69' WHERE id=?",(events['baptism'],))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'birth_locality','Vienna','Vienna','clear','Birth recorded in Vienna; later baptism in Voloshcha register, local house designation applies to rite only.'))
   if img==8919 and r['row']=='loose signed attestation':
    c.execute("UPDATE record SET record_type='signed_birth_baptism_attestation',source_script='Zyyy' WHERE id=?",(rid,))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'signed_attestation_literal','Die 4a Septembris 1882 sub Nro domus 189 natus et eadem die, mense et anno baptisatus atque confirmatus Joannes',None,'clear','Separate signed loose attestation, same-day baptism and confirmation explicitly stated.'))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'attestation_signature_date','18° н.с. Сентября 1882','1882-09-18','qualified','Date of signed insertion, not a second ceremony.'))
   if (img,r['row'])==(8943,'loose signed legitimation attestation'):
    c.execute("UPDATE record SET record_type='signed_birth_baptism_attestation' WHERE id=?",(rid,))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'attestation_signature_date','die 16a novembris 1896','1896-11-16','clear','Date of signature; also expressly date of acknowledgment.'))
    c.execute("UPDATE event SET locality_original=NULL,locality_normalized=NULL WHERE id=?",(events['legitimation'],))
    c.execute("UPDATE event SET locality_original='Woloszcza',locality_normalized='Voloshcha',house_number_original='65' WHERE id=?",(events['paternity_acknowledgment'],))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'father_house_at_acknowledgment','65','65','clear','House of father as of acknowledgment, not birth house.'))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'marriage_attestation_date','die 9a novembris 1890','1890-11-09','clear','Signed 1896 letter reports the earlier marriage; place not stated.'))
   if (img,r['row'])==(8931,'right row 4'):
    c.execute("UPDATE event SET locality_original=NULL,locality_normalized=NULL WHERE id=?",(events['legitimation'],))
   if (img,r['row'])==(8928,'loose signed emergency baptism'):
    c.execute("UPDATE record SET record_type='signed_birth_baptism_attestation' WHERE id=?",(rid,))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'attestation_signature_date','6 February 1891','1891-02-06','clear','Date of signed letter, not date of birth or baptism.'))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'emergency_baptism','in casu necessitatis',None,'clear','Roman Catholic priest reports emergency baptism on 19 July 1884; birth place and house stated, date not given.'))
    c.execute("UPDATE event SET locality_original='Woloszcza sub no. 7',locality_normalized='Voloshcha' WHERE id=?",(events['birth'],))
    c.execute("UPDATE event SET locality_original=NULL,locality_normalized=NULL WHERE id=?",(events['baptism'],))
   # Explicitly annotate later pencil/parenthesized designations as separate
   # source observations, never silently replace original conscription number.
   alternate={(8833,'left row 4'):'232',(8852,'left row 5'):'261',(8858,'right row 2'):'272',(8864,'left row 4'):'278',(8876,'right row 4'):'298',(8890,'left row 6'):'305',(8922,'left row 2'):'249',(8932,'left row 2'):'310', (8938,'right row 6'):'337',(8937,'right row 2'):'321',(8937,'right row 1'):'249',(8947,'left row 3'):'319'}.get((img,r['row']))
   if alternate:
    try:from .ingest_houses import uid as huid
    except ImportError:from ingest_houses import uid as huid
    era='Numbering era unresolved';did=huid('designation:'+local+'|'+era+'|'+alternate)
    c.execute('INSERT OR IGNORE INTO house_designation VALUES(?,?,?,?,?)',(did,alternate,local,era,'provisional'))
    did=c.execute('SELECT id FROM house_designation WHERE number_literal=? AND locality_scope=? AND numbering_era=?',(alternate,local,era)).fetchone()[0]
    eid=events['birth'];c.execute('INSERT OR IGNORE INTO house_number_observation VALUES(?,?,?,?,?,?,?)',(huid('observation:'+eid+'|'+alternate),did,eid,rid,alternate,local,'later_source_house_annotation'))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'later_house_annotation',alternate,alternate,'qualified','Later pencil or parenthesized annotation; original house remains distinct.'))
   if img==8910 and r['row']=='right row 3':
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'crossed_out_house_number','73',None,'clear','Original 73 crossed out and replaced by 203. Not an independent occupancy or house event.'))
   if (img,r['row'])==(8939,'left row 6'):
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'crossed_out_maternal_grandfather','Constantini Lew',None,'clear','Name crossed out and replaced by Andreae Lew; no distinct person inferred.'))
   if (img,r['row'])==(8947,'left row 3'):
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'crossed_out_mother_given_name','Catharina',None,'clear','Mother given name crossed out and changed to Maria; corrected literal preserved.'))
   norm=norm_cyr if script=='Cyrl' else person_name
   surname=cyr_surname if script=='Cyrl' else latin_surname
   original_pids={}
   def add(role,raw,sn,eventtypes,key=None):
    if not raw:return None
    actual_script='Cyrl' if img==8888 and r['row']=='right row 1' and re.search(r'[\u0400-\u052f]',raw) else script
    actual_norm=norm_cyr if actual_script=='Cyrl' else person_name
    pid=uid(rid+':person:'+(key or role));oid=uid(rid+':observation:'+(key or role))
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-30T00:00:00Z','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,actual_script,None,'Explicit original register phrase; reference roles do not imply presence.'))
    actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0];original_pids[actual]=pid
    for k in eventtypes:
     if k not in events:continue
     c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(events[k],oid,role))
    if new and raw.startswith('['):return actual
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as_written'),actual,oid,raw,actual_script,None,'as_written','observed',None))
    if sn and '[?' in sn:sn=None
    if names:=actual_norm(raw,sn):
     for val,sc,kind in [(names[0],'Cyrl','canonical_ukrainian'),(names[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,sc,'uk',kind,'proposed','Normalized or transliterated form, not original spelling.'))
    return actual
   def rel(a,p,b,k):
    if a and b and a!=b:c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+p+':'+original_pids[a]+':'+original_pids[b]),a,p,b,events[k],rid,'observed','Explicit original source relationship.'))
   father=field(r,'father',script);mother=field(r,'mother',script);mg=field(r,'maternal_grandfather',script)
   fs=pair_surname(father) if father else (pair_surname(mother) if not father else None)
   ms=surname(mg) if mg else None
   ch=add('child',('[unnamed stillborn '+r['sex']+']') if stillbirth else field(r,'child',script),fs,['birth','baptism','paternity_acknowledgment','legitimation']);dad=add('father',father,fs,(['legitimation','paternity_acknowledgment'] if ack else ['legitimation']) if legitimated else ['paternity_acknowledgment'] if ack else ['birth','baptism']);mom=add('mother',mother,ms,['birth','baptism','legitimation'])
   # New, source-specific Latin given-name forms not in the earlier dictionary.
   # Keep the literal observation; these are proposed Ukrainian/search forms,
   # with the parent's recorded surname used only as an indexing convention.
   if img>=8896 and not stillbirth and not person_name(r['child'],fs):
    spellings={'Benedictus':('Венедикт','Venedykt'),'Julianna':('Юліанна','Yulianna'),'Maxima':('Максима','Maksyma'),'Filemon':('Филимон','Fylymon'),'Thecla':('Текля','Teklia'),'Filippus':('Пилип','Pylyp'),'Photinia':('Фотинія','Fotyniia'),'Herasimus':('Герасим','Herasym'),'Helenna':('Олена','Olena'),'Maximus':('Максим','Maksym'),'Acilina':('Акилина','Akylina'),'Iryna':('Ірина','Iryna'),'Emilianus':('Еміліан','Emilian')}
    if gn:=spellings.get(r['child']):
     sn=surname_guess(fs) if fs else None
     oid=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(rid,'child')).fetchone()[0]
     for j,(sc,kind) in enumerate([('Cyrl','canonical_ukrainian'),('Latn','latin_alias')]):
      val=gn[j]+(' '+sn[j] if sn else '')
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),ch,oid,val,sc,'uk',kind,'proposed','Normalized search form, with surname from recorded parent, not literal newborn name.'))
   if img==8900 and r['row']=='right row 2' and r['child']=='Photinia':
    oid=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(rid,'child')).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':vulgo-Christina'),ch,oid,'Christina','Latn','la','other_alias','observed','Explicitly annotated vulgo Christina on the original birth entry.'))
   if img==8898 and r['row']=='right row 1' and r['child']=='Acilina':
    oid=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(rid,'child')).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':alternate-Aksina'),ch,oid,'Aksina','Latn',None,'other_alias','observed','Parenthetical alternate given name recorded in original entry.'))
   rel(dad,'father_of',ch,'legitimation' if legitimated else 'paternity_acknowledgment' if ack else 'birth');rel(mom,'mother_of',ch,'birth')
   if (img,r['row'])==(8943,'loose signed legitimation attestation'):
    mid=uid(rid+':marriage');events['marriage']=mid
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(mid,'marriage','die 9a novembris 1890','1890-11-09','day','Gregorian (assumed)',None,None,None,rid))
    for role,as_role in [('father','groom'),('mother','bride')]:
     oid=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(rid,role)).fetchone()[0]
     c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(mid,oid,as_role))
    rel(dad,'spouse_of',mom,'marriage')

   if (declaration:={(8851, 'right row 3'): ('+ 2. Октобрія 1871.', '1871-10-02'), (8860, 'right row 4'): ('+ 6/9 1874', '1874-09-06'), (8862, 'right row 2'): ('+ 21/4 1873', '1873-04-21'), (8862, 'right row 6'): ('+ 1/6 1873', '1873-06-01'), (8863, 'left row 2'): ('+ 10/11 1873', '1873-11-10'), (8863, 'right row 3'): ('+ 26/5 1874', '1874-05-26'), (8863, 'right row 5'): ('+ 24/2 1874', '1874-02-24'), (8864, 'left row 1'): ('+ 2/8 1873', '1873-08-02'), (8864, 'left row 2'): ('+ 9/8 1873', '1873-08-09'), (8864, 'left row 4'): ('+ 10/12 1879', '1879-12-10'), (8864, 'right row 1'): ('+ 26/8 1874', '1874-08-26'), (8864, 'right row 6'): ('+ 12/8 1873', '1873-08-12'), (8866, 'right row 1'): ('+ 1/1 1875', '1875-01-01'), (8866, 'right row 3'): ('+ 29/12 1873', '1873-12-29'), (8867, 'left row 1'): ('+ 12 Сент. 874', '1874-09-12'), (8867, 'right row 3'): ('+ 14. ок. 875', '1875-10-14'), (8869, 'right row 3'): ('+ 22 Nov. 874', '1874-11-22'), (8869, 'right row 4'): ('+ 16 Фев. 876', '1876-02-16'), (8871, 'right row 2'): ('+ 19 Apr. 884', '1884-04-19'), (8871, 'right row 5'): ('+ 6 Ноя. 886', '1886-11-06'), (8872, 'left row 6'): ('+ 26 Dek. 880', '1880-12-26'), (8873, 'left row 4'): ('+ 15 Лютого 1875', '1875-02-15'), (8873, 'right row 2'): ('+ 13 Мая 1879', '1879-05-13'), (8874, 'left row 2'): ('+ 3 Лютого 1884', '1884-02-03'), (8874, 'left row 3'): ('+ 1 Сентембрія 1875', '1875-09-01'), (8874, 'left row 5'): ('+ 1 Марта 1879', '1879-03-01'), (8875, 'left row 4'): ('+ 24 Іюлія 1875', '1875-07-24'), (8875, 'left row 6'): ('+ 3 Апрѣля 1883', '1883-04-03'), (8875, 'right row 1'): ('+ 11 Февраля 1878', '1878-02-11'), (8877, 'left row 4'): ('+ 4 Апрѣля 1885', '1885-04-04'), (8877, 'right row 3'): ('+ 14 Іюлія 1881', '1881-07-14'), (8878, 'left row 2'): ('+ 28 Августа 1876', '1876-08-28'), (8879, 'left row 1'): ('+12/1 1876', '1876-01-12'), (8881, 'left row 2a'): ('+1/4 1876', '1876-04-01'), (8881, 'left row 6'): ('+22/5 1877', '1877-05-22'), (8881, 'right row 1'): ('+14/5 1878', '1878-05-14'), (8881, 'right row 3'): ('+10/4 1891', '1891-04-10'), (8881, 'right row 4'): ('+13/1 1888', '1888-01-13'), (8883, 'right row 1'): ('+2/3 1883', '1883-03-02'), (8883, 'right row 3'): ('+2/3 1877', '1877-03-02'), (8885, 'left row 3'): ('+1/12 1876', '1876-12-01'), (8885, 'right row 1'): ('+3/1 1877', '1877-01-03'), (8886, 'left row 5'): ('+3/3 1877', '1877-03-03'), (8886, 'right row 6'): ('+2/6 1877', '1877-06-02'), (8887, 'left row 4'): ('+15/12 1890', '1890-12-15'), (8887, 'right row 3'): ('+9/5 1881', '1881-05-09'), (8887, 'right row 6'): ('+21/1 1879', '1879-01-21'), (8888, 'left row 5'): ('+28/7 1877', '1877-07-28'), (8888, 'right row 1'): ('+4/8 1877', '1877-08-04'), (8888, 'right row 4'): ('+15/9 1877', '1877-09-15'), (8889, 'left row 2a'): ('+23/6 1879', '1879-06-23'), (8889, 'left row 3'): ('+1/9 1877', '1877-09-01'), (8890, 'left row 5'): ('+11/4 1882', '1882-04-11'), (8894, 'left row 4'): ('+3/3 1878', '1878-03-03'), (8896, 'right row 6'): ('+26/9 1878', '1878-09-26'), (8897, 'right row 2'): ('+13/12 1880', '1880-12-13'), (8897, 'right row 5'): ('+28/7 1879', '1879-07-28'), (8898, 'left row 2'): ('+19/9 878', '1878-09-19'), (8898, 'right row 4'): ('+18/12 878', '1878-12-18'), (8898, 'right row 5'): ('+8/2 1880', '1880-02-08'), (8900, 'right row 1'): ('+26/11 1878', '1878-11-26'), (8901, 'left row 3'): ('+25/1 1882', '1882-01-25'), (8901, 'right row 3'): ('+25/3 1886', '1886-03-25'), (8902, 'left row 2'): ('+21/1 1881', '1881-01-21'), (8902, 'left row 4'): ('+22/12 1899', '1899-12-22'), (8902, 'left row 5'): ('+17/7 904', '1904-07-17'), (8902, 'left row 6'): ('+27/2 1882', '1882-02-27'), (8902, 'right row 2a'): ('+18/9 1879', '1879-09-18'), (8902, 'right row 3'): ('+14/11 1880', '1880-11-14'), (8903, 'left row 2'): ('+23/1 1882', '1882-01-23'), (8903, 'right row 1'): ('+1/8 1879', '1879-08-01'), (8903, 'right row 3'): ('+16/2 1881', '1881-02-16'), (8904, 'right row 4'): ('+2/7 1880', '1880-07-02'), (8905, 'left row 3a'): ('+20/12 1879', '1879-12-20'), (8906, 'left row 4'): ('+19/11 1879', '1879-11-19'), (8907, 'left row 2'): ('+29/1 1881', '1881-01-29'), (8907, 'left row 3'): ('+20/1 1883', '1883-01-20'), (8907, 'right row 3'): ('+18/8 1881', '1881-08-18'), (8908, 'left row 1'): ('+15/1 1884', '1884-01-15'), (8908, 'left row 6'): ('+5/3 1882', '1882-03-05'), (8908, 'right row 2'): ('+1/1 1881', '1881-01-01'), (8909, 'left row 3'): ('+22/3 1882', '1882-03-22'), (8909, 'left row 4'): ('+27/2 1886', '1886-02-27'), (8909, 'left row 6'): ('+15/3 1881', '1881-03-15'), (8909, 'right row 1'): ('+25/8 1880', '1880-08-25'), (8909, 'right row 4'): ('+21/8 1893', '1893-08-21'), (8910, 'left row 3'): ('+1/11 1891', '1891-11-01'), (8911, 'left row 2'): ('+9/8 1881', '1881-08-09'), (8911, 'right row 6'): ('+16/12 1883', '1883-12-16'), (8912, 'left row 4'): ('+22/5 1881', '1881-05-22'), (8912, 'right row 1'): ('+25/12 1886', '1886-12-25'), (8912, 'right row 4'): ('+8/3 882', '1882-03-08'), (8913, 'left row 4'): ('+29/1 1882', '1882-01-29'), (8913, 'left row 5'): ('+13/10 1886', '1886-10-13'), (8913, 'right row 5'): ('+17/10 881', '1881-10-17'), (8913, 'right row 6'): ('+24/10 881', '1881-10-24'), (8914, 'left row 1'): ('+24/12 883', '1883-12-24'), (8914, 'left row 3'): ('+28/3 885', '1885-03-28'), (8914, 'right row 1'): ('+1/3 883', '1883-03-01'), (8914, 'right row 2'): ('+29/3 889', '1889-03-29'), (8914, 'right row 6'): ('+7/5 886', '1886-05-07'), (8915, 'left row 2'): ('+25/1 886', '1886-01-25'), (8915, 'left row 3'): ('+14/3 882', '1882-03-14'), (8915, 'left row 4'): ('+12/2 1882', '1882-02-12'), (8915, 'left row 6'): ('+22/4 1882', '1882-04-22'), (8915, 'right row 1'): ('+7/2 1882', '1882-02-07'), (8915, 'right row 5'): ('+29/7 1883', '1883-07-29'), (8915, 'right row 6'): ('+22/2 1886', '1886-02-22'), (8916, 'left row 1'): ('+29/6 1882', '1882-06-29'), (8916, 'left row 4'): ('+23/3 1882', '1882-03-23'), (8916, 'right row 6'): ('+2/11 1886', '1886-11-02'), (8917, 'left row 1'): ('+13/5 1882', '1882-05-13'), (8917, 'left row 4'): ('+30/4 1886', '1886-04-30'), (8917, 'right row 1'): ('+23/4 882', '1882-04-23'), (8917, 'right row 2'): ('+9/1 884', '1884-01-09'), (8917, 'right row 3'): ('+31/5 882', '1882-05-31'), (8918, 'left row 4'): ('+29/7 882', '1882-07-29'), (8918, 'left row 5'): ('+19/8 882', '1882-08-19'), (8918, 'left row 6'): ('+5/10 887', '1887-10-05'), (8918, 'right row 6'): ('+10/4 884', '1884-04-10'), (8919, 'left row 1'): ('+1/5 884', '1884-05-01'), (8919, 'left row 3'): ('+1/11 884', '1884-11-01'), (8919, 'left row 5'): ('+15/9 884', '1884-09-15'), (8920, 'right row 2'): ('+1/10 882', '1882-10-01'), (8920, 'right row 3'): ('+12/3 884', '1884-03-12'), (8921, 'left row 3'): ('+27/2 884', '1884-02-27'), (8921, 'left row 5'): ('+5/4 887', '1887-04-05'), (8921, 'right row 2'): ('+8/12 884', '1884-12-08'), (8921, 'right row 5'): ('+1/10 884', '1884-10-01'), (8921, 'right row 6'): ('+30/12 883', '1883-12-30'), (8922, 'left row 1'): ('+27/4 883', '1883-04-27'), (8922, 'right row 3'): ('+25/3 883', '1883-03-25'), (8922, 'right row 6'): ('+1/2 885', '1885-02-01'), (8923, 'left row 4'): ('+3/5 883', '1883-05-03'), (8923, 'left row 5'): ('+1/12 886', '1886-12-01'), (8923, 'right row 1'): ('+30/8 883', '1883-08-30'), (8924, 'left row 1'): ('+7/10 886', '1886-10-07'), (8924, 'left row 3'): ('+7/1 887', '1887-01-07'), (8924, 'left row 4'): ('+1/8 883', '1883-08-01'), (8924, 'left row 6'): ('+16/5 884', '1884-05-16'), (8924, 'right row 1'): ('+20/8 883', '1883-08-20'), (8924, 'right row 2'): ('+24/3 885', '1885-03-24'), (8924, 'right row 3'): ('+30/8 883', '1883-08-30'), (8924, 'right row 5'): ('+13/9 883', '1883-09-13'), (8924, 'right row 6'): ('+24/1 886', '1886-01-24'), (8925, 'left row 1'): ('+2/4 884', '1884-04-02'), (8925, 'right row 1'): ('+22/10 883', '1883-10-22'), (8925, 'right row 2'): ('+2/3 884', '1884-03-02'), (8925, 'right row 3'): ('+2/1 884', '1884-01-02'), (8925, 'right row 4'): ('+19/9 884', '1884-09-19'), (8925, 'right row 5'): ('+13/12 885', '1885-12-13'), (8925, 'right row 6'): ('+25/6 889', '1889-06-25'), (8926, 'left row 1'): ('+14/5 884', '1884-05-14'), (8926, 'left row 5'): ('+9/10 1891', '1891-10-09'), (8926, 'left row 2'): ('+27 лютого 1886', '1886-02-27'), (8926, 'left row 3'): ('+14 лютого 1884', '1884-02-14'), (8926, 'right row 5'): ('+3 марта 1884', '1884-03-03'), (8926, 'right row 6'): ('+17 марта 1884', '1884-03-17'), (8927, 'left row 1'): ('+3/8 889', '1889-08-03'), (8927, 'left row 3'): ('+7/3 887', '1887-03-07'), (8927, 'right row 3'): ('+26/9 1886', '1886-09-26'), (8928, 'left row 1 twin 2'): ('+30/3 1886', '1886-03-30'), (8929, 'right row 6'): ('+13/2 1886', '1886-02-13'), (8930, 'left row 2'): ('+26/2 1887', '1887-02-26'), (8930, 'left row 5'): ('+14/10 1886', '1886-10-14'), (8930, 'right row 1'): ('+26/10 1886', '1886-10-26'), (8931, 'left row 4'): ('+26/9 1886', '1886-09-26'), (8931, 'right row 5'): ('+14/6 886', '1886-06-14'), (8932, 'left row 3'): ('+14/8 1885', '1885-08-14'), (8932, 'left row 5'): ('+13/10 1886', '1886-10-13'), (8932, 'right row 2'): ('+7/10 1886', '1886-10-07'), (8932, 'right row 4'): ('+29/7 1885', '1885-07-29'), (8932, 'right row 6'): ('+13/3 1886', '1886-03-13'), (8933, 'left row 1'): ('+10/4 1886', '1886-04-10'), (8933, 'left row 2'): ('+25/9 1885', '1885-09-25'), (8933, 'right row 1'): ('+29/11 1886', '1886-11-29'), (8933, 'right row 3 twin 1'): ('+31/1 1886', '1886-01-31'), (8933, 'right row 3 twin 2'): ('+14/1 1886', '1886-01-14'), (8933, 'right row 4'): ('+28/2 1886', '1886-02-28'), (8934, 'left row 2'): ('+5/2 1886', '1886-02-05'), (8934, 'left row 4'): ('+8/2 1886', '1886-02-08'), (8934, 'right row 1'): ('+18/8 1885', '1885-08-18'), (8934, 'right row 2'): ('+4/10 1885', '1885-10-04'), (8934, 'right row 3'): ('+4/6 1904', '1904-06-04'), (8934, 'right row 5'): ('+23/12 1885', '1885-12-23'), (8935, 'left row 2'): ('+26/10 1886', '1886-10-26'), (8935, 'left row 4'): ('+10/6 1888', '1888-06-10'), (8935, 'right row 4'): ('+21/6 1886', '1886-06-21'), (8935, 'right row 5'): ('+16/1 1887', '1887-01-16'), (8936, 'left row 1'): ('+20/12 1885', '1885-12-20'), (8936, 'left row 3'): ('+18/9 1886', '1886-09-18'), (8936, 'left row 4'): ('+14/12 1886', '1886-12-14'), (8936, 'right row 6'): ('+29/11 1890', '1890-11-29'), (8927, 'left row 2'): ('+29 мая 1884', '1884-05-29'), (8928, 'left row 6'): ('+5. июля 1885', '1885-07-05'), (8929, 'right row 1'): ('+4. Вересня 1884', '1884-09-04'), (8929, 'right row 4'): ('+19/8 1885', '1885-08-19'), (8929, 'right row 5'): ('+13/11 906', '1906-11-13'), (8930, 'left row 4'): ('+27. Вересня 1884', '1884-09-27'), (8930, 'left row 6'): ('+19. апрѣля 1885', '1885-04-19'), (8931, 'left row 1'): ('+10. листопада 1884', '1884-11-10'), (8931, 'left row 2'): ('+16. листопада 1884', '1884-11-16'), (8931, 'right row 3'): ('+8. апрѣля 1885', '1885-04-08'), (8936, 'right row 4'): ('+умеръ д. 28. Лютого 1886', '1886-02-28'), (8936, 'right row 5'): ('+умеръ 23. Березня 1886', '1886-03-23'), (8937, 'left row 1'): ('+17/7 1886', '1886-07-17'), (8937, 'left row 2'): ('+9/7 1893', '1893-07-09'), (8937, 'right row 5'): ('+23/1 1887', '1887-01-23'), (8938, 'left row 4'): ('+27/5 1890', '1890-05-27'), (8938, 'left row 6'): ('+26/7 1887', '1887-07-26'), (8938, 'right row 2'): ('+14/10 1886', '1886-10-14'), (8938, 'right row 3'): ('+11/8 1887', '1887-08-11'), (8939, 'left row 5'): ('+29/9 1887', '1887-09-29'), (8939, 'right row 2'): ('+23/2 1887', '1887-02-23'), (8939, 'right row 3'): ('+24/10 1890', '1890-10-24'), (8940, 'left row 4'): ('+4/3 1887', '1887-03-04'), (8940, 'right row 1'): ('+16/3 1896', '1896-03-16'), (8940, 'right row 5'): ('+30/1 1887', '1887-01-30'), (8941, 'left row 1'): ('+2/11 1895', '1895-11-02'), (8941, 'left row 4'): ('+18/9 1887', '1887-09-18'), (8941, 'right row 4'): ('+23/3 1890', '1890-03-23'), (8941, 'right row 6'): ('+23/8 1887', '1887-08-23'), (8943, 'left row 1'): ('+27/1 1894', '1894-01-27'), (8943, 'left row 5'): ('+14/9 1889', '1889-09-14'), (8943, 'left row 6'): ('+4/1 1889', '1889-01-04'), (8945, 'right row 2'): ('+11/7 1887', '1887-07-11'), (8945, 'right row 5'): ('+2/10 1888', '1888-10-02'), (8946, 'left row 4'): ('+29/8 1890', '1890-08-29'), (8946, 'right row 2'): ('+15/12 1888', '1888-12-15'), (8946, 'right row 5'): ('+15/11 1888', '1888-11-15'), (8947, 'left row 4'): ('+18/9 1891', '1891-09-18'), (8947, 'right row 2'): ('+15/11 1890', '1890-11-15'), (8947, 'right row 3'): ('+18/12 1887', '1887-12-18'), (8947, 'right row 4'): ('+24/5 1893', '1893-05-24'), (8947, 'right row 5'): ('+5/5 1892', '1892-05-05'), (8938, 'right row 1'): ('+29 Julii 1886', '1886-07-29'), (8946, 'left row 1'): ('+12/10 1887', '1887-10-12'), (8937,'left row 3'):('+3/9 1891','1891-09-03'), (8943,'left row 3'):('+7/12 1889','1889-12-07'), (8946,'left row 2'):('+15/9 1890','1890-09-15')}.get((img,r['row']))):
    deathid=uid(rid+':death');deathliteral,deathdate=declaration
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(deathid,'death',deathliteral,deathdate,'day','Gregorian (assumed)',None,None,None,rid))
    childobs=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(rid,'child')).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(deathid,childobs,'deceased'))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'death_annotation_literal',deathliteral,deathdate,'clear','Date explicitly annotated on the birth entry; death locality and house unrecorded.'))

   if (img,r['row']) in {(8915,'left row 1'),(8916,'right row 3'),(8923,'right row 4'),(8931,'right row 4'),(8945,'right row 4')}:
    emid=uid(rid+':emigration')
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(emid,'emigration','ausgewandert',None,'unknown',None,None,None,None,rid))
    childobs=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(rid,'child')).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(emid,childobs,'emigrant'))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'emigration_annotation','ausgewandert',None,'clear','Later annotation says emigrated; date and destination unrecorded. The separate certificate date is not the migration date.'))
   if img==8919 and r['row']=='loose signed attestation':
    cfid=uid(rid+':confirmation')
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(cfid,'confirmation','4a Septembris 1882','1882-09-04','day','Gregorian (assumed)','Voloshcha','Voloshcha',None,rid))
    childobs=c.execute('SELECT id FROM observation WHERE source_record_id=? AND role=?',(rid,'child')).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(cfid,childobs,'confirmed'))
   if new and is_jewish:
    for key in ('witness_1','witness_2'):
     v=r.get(key,'');w=add('birth_witness',v,pair_surname(v),['birth'],key=key);rel(w,'witness_to_birth_of',ch,'birth')
   if ack:
    for key in ('acknowledgment_witness_1','acknowledgment_witness_2'):
     v=r.get(key,'');w=add('paternity_acknowledgment_witness',v,pair_surname(v),['paternity_acknowledgment'],key=key);rel(w,'witness_to_parentage_acknowledgment_of',ch,'paternity_acknowledgment')
   for fld,role,kind,parent in [('paternal_grandfather','paternal_grandfather_reference','father_of',dad),('paternal_grandmother','paternal_grandmother_reference','mother_of',dad),('maternal_grandfather','maternal_grandfather_reference','father_of',mom),('maternal_grandmother','maternal_grandmother_reference','mother_of',mom)]:
    raw=field(r,fld,script);context='legitimation' if (img,r['row'])==(8931,'right row 4') and fld.startswith('paternal_') else 'birth';pid=add(role,raw,surname(raw),[context]);rel(pid,kind,parent,context)
   for fld,role in [('sponsor_1','godfather'),('sponsor_2','godmother')]:
    raw=field(r,fld,script)
    if no_rite:continue
    if (img,r['row'])==(8918,'right row 5'):
     if raw:add('baptism_named_attendant',raw,pair_surname(raw),['baptism'],key=fld+':qualified')
     continue
    if (img,r['row'],fld)==(8921,'right row 5','sponsor_2'):role='godfather'
    ss=pair_surname(raw)
    if ss and ss.casefold() in ('жена','дочка','uxor','filia'):ss=None
    sponsor=add(role,raw,ss,['baptism'],key=fld if (img,r['row'])==(8921,'right row 5') else None);rel(sponsor,role+'_of',ch,'baptism')
    pat=r'\b(?:жена|дочка)\s+(.+?)(?:\s*\+)?$' if script=='Cyrl' else r'\b(?:uxor|filia)\s+(.+)$'
    if raw and (m:=re.search(pat,raw,re.I)):
     kin=m.group(1).strip();spouse='жена' in raw or 'uxor' in raw
     kp=add('sponsor_spouse_reference' if spouse else 'sponsor_father_reference',kin,surname(kin),['baptism'],key=fld+':named-relative')
     rel(kp,'spouse_of' if spouse else 'father_of',sponsor,'baptism')
   if script=='Cyrl':
    wid=re.search(r'вдова по (?:неб|пок)[.:]?\s*([^,]+?)(?:\s*,?\s*а дочка|$)',mother,re.I)
    if wid:
     raw=wid.group(1).strip()
     former=add('mother_former_spouse_reference',raw,surname(raw),['birth']);rel(former,'former_spouse_of',mom,'birth')
   mid=r.get('midwife_resolved_literal') or field(r,'midwife',script);m=add('midwife',mid,pair_surname(mid),['birth']);rel(m,'midwife_of',ch,'birth')
   if new and not no_rite and r.get('baptizing_priest'):
    raw=r['baptizing_priest'];priest=add('baptizing_priest',raw,pair_surname(raw),['baptism']);rel(priest,'baptized_child',ch,'baptism')
   if new and script=='Latn' and (wid:=re.search(r'vidua post p\.d\. (.+?)(?: et filia|$)',mother,re.I)):
    raw='Joannem Necypor' if (img,r['row']) in {(8926,'left row 1'),(8935,'right row 1')} else wid.group(1);former=add('mother_former_spouse_reference',raw,surname(raw),['birth']);rel(former,'former_spouse_of',mom,'birth')
  print(img,n,script)
 ingest_correspondence(c)
 ingest_circular(c)
 ingest_historical_commentary(c)
 ingest_1877_sources(c)
 for firepath in sorted((BASE/'transcriptions').glob('tsdial-201-4a-6360-fire-*.json')):ingest_fire(c,firepath)
 # An inference, never a recorded house observation. Source record and ordinal
 # remain independently addressable through stable source observation IDs.
 if (BASE/'transcriptions'/'tsdial-201-4a-6360-births-img8854.tsv').exists():
  fire_rid=uid('8848:p77 fire memorial')
  claim={'designation_id':'a968c168-c039-5200-8d1d-60d31ad1c8b1','event_id':uid(fire_rid+':village_fire'),'observation_id':uid(fire_rid+':observation:householder:35'),'status':'probable','evidence_record_ids':[uid(f'{image}:{row}') for image,row in [(8808,'left row 4'),(8838,'left row 6'),(8847,'right row 7'),(8854,'right row 2')]],'explanation_key':'fireHouse45Explanation'}
  explanation='The fire memorial names Andrus Lev, son of Harasym, as householder 35. Birth records place Andreas Lev, son of Harasym, and his wife Sophia at no. 45 in 1861, 1868, March 1870 and November 1871. No. 45 was probably affected, but the memorial records no house number and the later entry does not establish whether the building was repaired or replaced.'
  assert all(c.execute('SELECT 1 FROM record WHERE id=?',(r,)).fetchone() for r in claim['evidence_record_ids'])
  assert c.execute('SELECT 1 FROM observation WHERE id=?',(claim['observation_id'],)).fetchone()
  c.execute('INSERT OR REPLACE INTO record_field VALUES(?,?,?,?,?,?)',(fire_rid,'inferred_house_claim_45',None,json.dumps(claim,ensure_ascii=False,sort_keys=True),'qualified',explanation))
 assert not c.execute('pragma foreign_key_check').fetchall();c.commit()
if __name__=='__main__':ingest()
