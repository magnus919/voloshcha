BEGIN TRANSACTION;
CREATE TABLE decision_evidence (
  decision_id TEXT NOT NULL REFERENCES identity_decision(id), record_id TEXT NOT NULL REFERENCES record(id),
  stance TEXT NOT NULL CHECK(stance IN('supports','contradicts','context')), PRIMARY KEY(decision_id,record_id)
);
CREATE TABLE event (
  id TEXT PRIMARY KEY CHECK(length(id)=36), event_type TEXT NOT NULL,
  date_original TEXT, date_normalized TEXT, date_precision TEXT NOT NULL,
  calendar TEXT, locality_original TEXT, locality_normalized TEXT,
  house_number_original TEXT, source_record_id TEXT NOT NULL REFERENCES record(id)
);
INSERT INTO "event" VALUES('710371a8-69c5-58e8-9206-747c7948b500','death','D 12 Januarii','1785-01-12','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','7','1ebd25f5-2b5f-5096-a2ba-9795265863cb');
INSERT INTO "event" VALUES('9ba94208-0b4d-5975-ac7e-d5d4e2c61456','death','D 13 Januarii','1785-01-13','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','7','30d21b8a-9f77-5ad1-928e-1886c56af09a');
INSERT INTO "event" VALUES('42cddec5-392c-56f2-8917-58b6b72c1848','death','D 9 Martii','1785-03-09','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','88','97cec038-a9bc-5184-85e4-f25c443d57c3');
INSERT INTO "event" VALUES('e4fdc944-9108-57ee-8c3c-bf5ebce6b5b9','death','D 13 Martii','1785-03-13','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','14','12e99619-2238-5e9a-9b90-9b85b3da4b14');
INSERT INTO "event" VALUES('b72d568d-ea38-562e-8060-6b1dbb6d75b5','death','D 18 Martii','1785-03-18','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','14','6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5');
INSERT INTO "event" VALUES('abb50622-d176-5ed1-89ea-f67d9aa75679','death','D 21 Martii','1785-03-21','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','18','47105ec2-3ef5-5971-995c-b6cab2b38e50');
INSERT INTO "event" VALUES('de56bee1-7edf-5e10-a682-b594eaee02df','death','D 6 Aprilis','1785-04-06','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','65','6cdf607f-4369-514b-a86e-75b195f11294');
INSERT INTO "event" VALUES('c3cd3ee9-02f3-5623-85f1-00dbe024f067','death','D 9 Maji','1785-05-09','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','62','2ffa5f51-2e5b-55ea-b649-5d833447d0f5');
INSERT INTO "event" VALUES('26bc7b0c-7d0f-5ff9-88d3-9a0d14aea376','death','D 22','1785-05-22','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','52','6b047d03-5114-5cc0-90af-30b2980ec3bd');
INSERT INTO "event" VALUES('d6e39660-23da-5343-8790-1daf30430d0f','death','D 24 Junii','1785-06-24','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','44','28f35ec6-5010-5a43-91aa-70b2ac4ab026');
INSERT INTO "event" VALUES('774e3a53-3dfd-5495-951b-996f5f1fd42a','death','D 19 Julii','1785-07-19','day','Gregorian (assumed)','Voloshcha parish','Voloshcha parish','68','4a065559-9308-5994-9815-fcb68863f36b');
INSERT INTO "event" VALUES('56c97b7c-e019-539a-931d-3bf59d906224','birth',NULL,'1824-06-18','day','Gregorian (assumed)','Voloshcha','Voloshcha','65','3ec635e5-58b2-5b13-9ef5-0de9222b188b');
INSERT INTO "event" VALUES('94e45fd4-91ec-5968-b28f-cc49656f4af3','baptism',NULL,'1824-06-18','day','Gregorian (assumed)','Voloshcha','Voloshcha','65','3ec635e5-58b2-5b13-9ef5-0de9222b188b');
INSERT INTO "event" VALUES('6e789258-81c7-5f0a-b78d-f6a6a37d81f1','birth',NULL,'1821-11','month','Gregorian (assumed)','Voloshcha','Voloshcha','65','22d4a01d-6d28-5b35-8104-3e895c4d4249');
INSERT INTO "event" VALUES('2f015489-0d76-5a51-8d97-308aef4f26c2','birth',NULL,'1835-01-08','day','Gregorian (assumed)','Voloshcha','Voloshcha','57','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4');
INSERT INTO "event" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','marriage',NULL,'1861-06-23','day','Gregorian (assumed)','Voloshcha','Voloshcha','101; 70','94cf76a4-aed9-54ac-8235-d81e7139649a');
CREATE TABLE event_participation (
  event_id TEXT NOT NULL REFERENCES event(id), observation_id TEXT NOT NULL REFERENCES observation(id),
  role TEXT NOT NULL, PRIMARY KEY(event_id,observation_id,role)
);
INSERT INTO "event_participation" VALUES('710371a8-69c5-58e8-9206-747c7948b500','16826103-a2ee-5287-b502-7ae6bcc2a94c','deceased');
INSERT INTO "event_participation" VALUES('9ba94208-0b4d-5975-ac7e-d5d4e2c61456','40b74ea5-a4cb-5e72-a913-6edccd467806','deceased');
INSERT INTO "event_participation" VALUES('42cddec5-392c-56f2-8917-58b6b72c1848','838e392b-730c-5158-865e-55e054bda39d','deceased');
INSERT INTO "event_participation" VALUES('e4fdc944-9108-57ee-8c3c-bf5ebce6b5b9','a20f2a68-0be0-5a11-92db-97bc655ab468','deceased');
INSERT INTO "event_participation" VALUES('b72d568d-ea38-562e-8060-6b1dbb6d75b5','f244192a-d517-5e55-a12c-b598c26005b3','deceased');
INSERT INTO "event_participation" VALUES('abb50622-d176-5ed1-89ea-f67d9aa75679','8f03e5af-03bd-5134-8402-269a1e58495c','deceased');
INSERT INTO "event_participation" VALUES('de56bee1-7edf-5e10-a682-b594eaee02df','e2f28ab4-6d4c-5cbf-b155-443d918cb7f5','deceased');
INSERT INTO "event_participation" VALUES('c3cd3ee9-02f3-5623-85f1-00dbe024f067','127ca213-ae5f-549f-b2db-56321de94dd8','deceased');
INSERT INTO "event_participation" VALUES('26bc7b0c-7d0f-5ff9-88d3-9a0d14aea376','25749e4b-4c0e-54e9-ad37-08ade8098498','deceased');
INSERT INTO "event_participation" VALUES('d6e39660-23da-5343-8790-1daf30430d0f','089ff273-9c85-5512-b21f-83022967e0ef','deceased');
INSERT INTO "event_participation" VALUES('774e3a53-3dfd-5495-951b-996f5f1fd42a','b13efbf3-ae77-55c5-a841-d0b4cc360d1f','deceased');
INSERT INTO "event_participation" VALUES('56c97b7c-e019-539a-931d-3bf59d906224','d0cef192-d0ab-5470-a164-d0a69afe70bd','child');
INSERT INTO "event_participation" VALUES('56c97b7c-e019-539a-931d-3bf59d906224','0c2aff12-1bd2-5cba-8d8d-bfa8da9c5fb8','father');
INSERT INTO "event_participation" VALUES('56c97b7c-e019-539a-931d-3bf59d906224','54215273-05ff-5e96-ab62-ad89dde5a640','mother');
INSERT INTO "event_participation" VALUES('56c97b7c-e019-539a-931d-3bf59d906224','c84e3461-8454-5775-a69f-759a08131f87','godfather');
INSERT INTO "event_participation" VALUES('56c97b7c-e019-539a-931d-3bf59d906224','f2df2904-1d47-5377-9553-5ca676b27c7c','godmother');
INSERT INTO "event_participation" VALUES('94e45fd4-91ec-5968-b28f-cc49656f4af3','0c2aff12-1bd2-5cba-8d8d-bfa8da9c5fb8','father');
INSERT INTO "event_participation" VALUES('94e45fd4-91ec-5968-b28f-cc49656f4af3','54215273-05ff-5e96-ab62-ad89dde5a640','mother');
INSERT INTO "event_participation" VALUES('94e45fd4-91ec-5968-b28f-cc49656f4af3','c84e3461-8454-5775-a69f-759a08131f87','godfather');
INSERT INTO "event_participation" VALUES('94e45fd4-91ec-5968-b28f-cc49656f4af3','d0cef192-d0ab-5470-a164-d0a69afe70bd','child');
INSERT INTO "event_participation" VALUES('94e45fd4-91ec-5968-b28f-cc49656f4af3','f2df2904-1d47-5377-9553-5ca676b27c7c','godmother');
INSERT INTO "event_participation" VALUES('6e789258-81c7-5f0a-b78d-f6a6a37d81f1','515be739-66c0-596e-ae5a-1e6e7eceee0e','child');
INSERT INTO "event_participation" VALUES('6e789258-81c7-5f0a-b78d-f6a6a37d81f1','dbaf1779-8cec-5686-8a60-3e5b6a5f290e','father');
INSERT INTO "event_participation" VALUES('6e789258-81c7-5f0a-b78d-f6a6a37d81f1','6d336b37-ec0e-559c-a4bc-7dcf6ad2791b','mother');
INSERT INTO "event_participation" VALUES('6e789258-81c7-5f0a-b78d-f6a6a37d81f1','3ae2bc40-6740-5fa0-acb8-5cdccdcbf068','godfather');
INSERT INTO "event_participation" VALUES('6e789258-81c7-5f0a-b78d-f6a6a37d81f1','df3dfcfb-f581-5c5c-a32f-07fb4766d43f','godmother');
INSERT INTO "event_participation" VALUES('2f015489-0d76-5a51-8d97-308aef4f26c2','28713f45-ef3c-572d-9531-a3520e88481e','child');
INSERT INTO "event_participation" VALUES('2f015489-0d76-5a51-8d97-308aef4f26c2','635200bd-1920-5596-9ff7-42a9e3d56f5b','father');
INSERT INTO "event_participation" VALUES('2f015489-0d76-5a51-8d97-308aef4f26c2','a50f6af5-22c8-5eca-9e2b-5070584ffc25','mother');
INSERT INTO "event_participation" VALUES('2f015489-0d76-5a51-8d97-308aef4f26c2','999945f0-4a3b-5cbb-9aab-82c0af24c780','godfather');
INSERT INTO "event_participation" VALUES('2f015489-0d76-5a51-8d97-308aef4f26c2','f1687ab4-b070-5914-91d0-eef3edc40a07','godmother');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','9dae885e-1dee-5284-bd5c-e9e83f8c2c7b','groom');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','26386994-64e0-591c-bc49-216b514e958c','groom_father');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','ac435969-032d-509a-8aba-807ff5ae90e8','groom_mother');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','cebf9081-6001-56c8-8717-b10717dce94b','bride');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','79d07535-25ad-50ec-a299-e946de617fa3','bride_father');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','b956fe15-c5ed-5fb7-9f42-12efd138db8c','bride_mother');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','cc16dc19-706b-5cf9-8934-9eee77a32273','witness');
INSERT INTO "event_participation" VALUES('19d18fd1-c5bf-5030-bfae-caafa3e5371f','3560eee1-e6b4-549f-bc52-a05bfbba32d1','witness');
CREATE TABLE identity_decision (
  id TEXT PRIMARY KEY CHECK(length(id)=36), source_observation_id TEXT NOT NULL REFERENCES observation(id),
  candidate_person_id TEXT NOT NULL REFERENCES person(id),
  disposition TEXT NOT NULL CHECK(disposition IN('candidate','accepted','rejected','superseded')),
  reason TEXT NOT NULL, decided_at TEXT NOT NULL, supersedes_id TEXT REFERENCES identity_decision(id)
);
CREATE TABLE name_form (
  id TEXT PRIMARY KEY CHECK(length(id)=36), person_id TEXT NOT NULL REFERENCES person(id),
  observation_id TEXT REFERENCES observation(id), name TEXT NOT NULL,
  script TEXT NOT NULL, language TEXT, kind TEXT NOT NULL CHECK(kind IN('as_written','canonical_ukrainian','latin_alias','other_alias')),
  verification TEXT NOT NULL CHECK(verification IN('observed','proposed','verified')), notes TEXT
);
INSERT INTO "name_form" VALUES('2f9b1bf5-b359-55dd-9451-fd3349c5cc89','a238782e-8fd7-5703-a25e-0949cc6ebb7f','16826103-a2ee-5287-b502-7ae6bcc2a94c','Maria Gwozdziaczka','Latn',NULL,'as_written','observed','Feminine surname form; age and cause blank.');
INSERT INTO "name_form" VALUES('b144b1a2-359b-57bb-8ea5-a9a946b074f2','7746f483-85ae-54db-a863-2a6a4d425539','40b74ea5-a4cb-5e72-a913-6edccd467806','Thatianna Gwozdziaczka','Latn',NULL,'as_written','observed','Name letter reading tentative; age/cause blank.');
INSERT INTO "name_form" VALUES('90ca3f8c-7976-5ecc-bf46-87a3ff34f19e','6431bda0-8a56-55da-843f-97f34f878b0d','838e392b-730c-5158-865e-55e054bda39d','Marcellus Hruspis','Latn',NULL,'as_written','observed','Surname reading tentative.');
INSERT INTO "name_form" VALUES('30d86edf-2f98-510e-9c5f-819a54021b73','91da776e-5e7a-50c0-8faa-fcdcb80a2f2c','a20f2a68-0be0-5a11-92db-97bc655ab468','Maria Lesienkowa','Latn',NULL,'as_written','observed','Surname reading tentative, compare copy.');
INSERT INTO "name_form" VALUES('74e58d28-8d66-560d-b390-833f725a4b73','18628e00-ffba-5c13-a391-a149a284bfc6','f244192a-d517-5e55-a12c-b598c26005b3','Michael Lesienkow','Latn',NULL,'as_written','observed','Surname reading tentative, compare copy.');
INSERT INTO "name_form" VALUES('a6caaf64-6b10-5d76-9874-91175be7a6ae','2aabad51-28d7-5efa-a50d-dbbfc28a16e9','8f03e5af-03bd-5134-8402-269a1e58495c','Joannes Stebelski','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('91f42291-0e15-5c95-93d6-f9fe28a5a0d9','1dc2b67e-ea8b-54db-8830-eed2ab99d913','e2f28ab4-6d4c-5cbf-b155-443d918cb7f5','Gabriel Nieczypor','Latn',NULL,'as_written','observed','Age as stated; no inferred lineage.');
INSERT INTO "name_form" VALUES('fbbd1508-c343-576e-ae00-16a1d43e4ca3','1dc2b67e-ea8b-54db-8830-eed2ab99d913','e2f28ab4-6d4c-5cbf-b155-443d918cb7f5','Гаврило Нечипор','Cyrl','uk','canonical_ukrainian','proposed','Modern normalization; historical spelling unverified.');
INSERT INTO "name_form" VALUES('2ffef20f-dd92-5661-b020-7c255fbb3f88','1dc2b67e-ea8b-54db-8830-eed2ab99d913','e2f28ab4-6d4c-5cbf-b155-443d918cb7f5','Havrylo Nechypor','Latn','uk','latin_alias','proposed','Modern normalization; historical spelling unverified.');
INSERT INTO "name_form" VALUES('69e2fe6d-b734-53fd-a217-4c263ef44bcc','050a8acd-1529-548a-b903-3da19a775126','127ca213-ae5f-549f-b2db-56321de94dd8','Theodor Nieczypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('2db1ed4d-8791-5257-8daf-3ac46f2fee6c','61a98250-497d-513d-b638-19b6f716860e','25749e4b-4c0e-54e9-ad37-08ade8098498','Thoma Kapaczyk','Latn',NULL,'as_written','observed','Month carried forward from preceding entry; surname tentative.');
INSERT INTO "name_form" VALUES('b4291820-c03a-5eb1-a310-10f094cf5864','25079438-95d9-5d6a-b5f2-cd726cf5491c','089ff273-9c85-5512-b21f-83022967e0ef','Clementius Stebelski','Latn',NULL,'as_written','observed','Fraction as recorded.');
INSERT INTO "name_form" VALUES('3d6fb52c-417c-52ed-b02e-d867351286cf','1cff0908-ce0e-540c-87ad-ea99e72f05d8','b13efbf3-ae77-55c5-a841-d0b4cc360d1f','Maria Lanowa','Latn',NULL,'as_written','observed','Disease spelling approximate; verify.');
INSERT INTO "name_form" VALUES('39114a41-9ca8-51d8-a91a-adddf27c9fcd','a238782e-8fd7-5703-a25e-0949cc6ebb7f','16826103-a2ee-5287-b502-7ae6bcc2a94c','Марія Гвоздячка','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('7f1cd9a9-4c23-5432-a5d7-7078eb029c5a','a238782e-8fd7-5703-a25e-0949cc6ebb7f','16826103-a2ee-5287-b502-7ae6bcc2a94c','Mariia Hvozdiachka','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('2cc9c3d0-0c11-56f4-9742-1fee5663787a','7746f483-85ae-54db-a863-2a6a4d425539','40b74ea5-a4cb-5e72-a913-6edccd467806','Тетяна Гвоздячка','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('0f5573b0-fd38-5cfc-bb34-0532522ceecc','7746f483-85ae-54db-a863-2a6a4d425539','40b74ea5-a4cb-5e72-a913-6edccd467806','Tetiana Hvozdiachka','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('b4a19031-f795-5dcf-a587-03a4617b2653','6431bda0-8a56-55da-843f-97f34f878b0d','838e392b-730c-5158-865e-55e054bda39d','Марцелій Груспіс','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('ab8b841f-4f54-5401-bf5a-dc803e89878e','6431bda0-8a56-55da-843f-97f34f878b0d','838e392b-730c-5158-865e-55e054bda39d','Martselii Hruspis','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('996fbf5b-5d11-5514-8f11-9b3bf6f52940','91da776e-5e7a-50c0-8faa-fcdcb80a2f2c','a20f2a68-0be0-5a11-92db-97bc655ab468','Марія Лисенькова','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('ebf39c9b-5cf2-596a-91e8-971960080c7a','91da776e-5e7a-50c0-8faa-fcdcb80a2f2c','a20f2a68-0be0-5a11-92db-97bc655ab468','Mariia Lysenkova','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('3cbd7016-1a5a-563b-b45e-5cbe1f0042eb','18628e00-ffba-5c13-a391-a149a284bfc6','f244192a-d517-5e55-a12c-b598c26005b3','Михайло Лисеньків','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('6bc672ff-1f09-53d0-9616-672c2c94f677','18628e00-ffba-5c13-a391-a149a284bfc6','f244192a-d517-5e55-a12c-b598c26005b3','Mykhailo Lysenkiv','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('29fd807b-848e-512a-8532-5af4dd1b4006','2aabad51-28d7-5efa-a50d-dbbfc28a16e9','8f03e5af-03bd-5134-8402-269a1e58495c','Іван Стебельський','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('a8549183-6f9c-53ca-b3e6-4a867c413887','2aabad51-28d7-5efa-a50d-dbbfc28a16e9','8f03e5af-03bd-5134-8402-269a1e58495c','Ivan Stebelskyi','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('516dcebd-cca3-5dff-bd4b-66b2ab892c1b','050a8acd-1529-548a-b903-3da19a775126','127ca213-ae5f-549f-b2db-56321de94dd8','Федір Нечипор','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('19ee1b18-445a-5463-ac89-fe67cd35c834','050a8acd-1529-548a-b903-3da19a775126','127ca213-ae5f-549f-b2db-56321de94dd8','Fedir Nechypor','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('de86c438-3942-5996-be2a-30ef5aea92da','61a98250-497d-513d-b638-19b6f716860e','25749e4b-4c0e-54e9-ad37-08ade8098498','Тома Капачик','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('88492806-800d-5c29-b32c-e62e3de547f1','61a98250-497d-513d-b638-19b6f716860e','25749e4b-4c0e-54e9-ad37-08ade8098498','Toma Kapachyk','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('be35936b-adad-52f7-aedc-a519003ce7cb','25079438-95d9-5d6a-b5f2-cd726cf5491c','089ff273-9c85-5512-b21f-83022967e0ef','Климент Стебельський','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('ff03f4e0-4086-5870-b5d9-bbf77a9e35f3','25079438-95d9-5d6a-b5f2-cd726cf5491c','089ff273-9c85-5512-b21f-83022967e0ef','Klyment Stebelskyi','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('ec6e6d89-8cc2-5093-9e88-25cff71c1ecf','1cff0908-ce0e-540c-87ad-ea99e72f05d8','b13efbf3-ae77-55c5-a841-d0b4cc360d1f','Марія Ланова','Cyrl','uk','canonical_ukrainian','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('dd0e9e4e-456e-564f-a4b8-611805225113','1cff0908-ce0e-540c-87ad-ea99e72f05d8','b13efbf3-ae77-55c5-a841-d0b4cc360d1f','Mariia Lanova','Latn','uk','latin_alias','proposed','Tentative modern normalization; source Latin form remains authoritative.');
INSERT INTO "name_form" VALUES('91462772-ebd1-5fd2-b8a0-9a4b075314ed','ce00b340-6224-5564-949d-971dcd94aa0f',NULL,'Федір Нечипор','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('f1945c14-7ccb-569e-ac7e-a876680231fa','ce00b340-6224-5564-949d-971dcd94aa0f',NULL,'Fedir Nechypor','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('5f81739d-4e75-52be-bcde-582d5a7a512f','76720c0b-806b-5217-ab35-22e909251177',NULL,'Олексій Нечипор','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('f0236ecf-2c78-5a08-86a1-f22f830f8a35','76720c0b-806b-5217-ab35-22e909251177',NULL,'Oleksii Nechypor','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('670e0b74-f5d8-584a-9180-f8153ccc7f34','dbcf9684-2d85-5c98-853a-1b116556ec80',NULL,'Анна Каламон','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('5a3703db-bfde-513c-9386-1d5841925725','dbcf9684-2d85-5c98-853a-1b116556ec80',NULL,'Anna Kalamon','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('df049961-acd8-5376-9ae6-41f6ab13cb32','f99f196d-9b2f-5c33-b642-b09661ff7335',NULL,'Василь Крупач','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('fc236170-5e67-5ff7-bf4d-9d96d8f27018','f99f196d-9b2f-5c33-b642-b09661ff7335',NULL,'Vasyl Krupach','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('56db2526-e1aa-50aa-ad93-7818bb03d29c','bcc92d3c-e21f-540f-91cf-71f0a5c4583c',NULL,'Анна Стебельська','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('ce6feb6d-81a6-5895-9212-087444bfff68','bcc92d3c-e21f-540f-91cf-71f0a5c4583c',NULL,'Anna Stebelska','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('722d51ea-f9d4-5bc8-ab5e-ae6dc991882d','204c23c4-56d1-5aa0-a886-0a00e252c911',NULL,'Кузьма Нечипор','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('8cb5efb2-e151-5e18-acdd-3d48fb98ec41','204c23c4-56d1-5aa0-a886-0a00e252c911',NULL,'Kuzma Nechypor','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('930c55f7-bcf3-513b-bd7e-3f013cb3ee60','807039d0-ef1f-550c-8b55-c17b48bd36c2',NULL,'Марія Пінчак','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('fd2114dd-0d6b-5de0-92f4-b0aa85051c5a','807039d0-ef1f-550c-8b55-c17b48bd36c2',NULL,'Mariia Pinchak','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('ebb1b978-57b6-5f12-9cd5-33711bdfff2a','93049d40-714d-5cdf-b9c5-d2d614455b6c',NULL,'Пантелеймон Пінчак','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('332a15e2-af5b-5540-be73-980e78d5de9b','93049d40-714d-5cdf-b9c5-d2d614455b6c',NULL,'Panteleimon Pinchak','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('622fd2d4-b5d8-5ee0-92f8-da89a0564165','122a63b2-1364-51cb-8949-4caaed1b9f87',NULL,'Марія Чайка','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('e778111a-12a4-5a5d-9e5a-af18a3e9b150','122a63b2-1364-51cb-8949-4caaed1b9f87',NULL,'Mariia Chaika','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('1eaac33b-89bf-5372-be4a-0bc8fc35ab74','dbaed5a4-a3b2-5d25-9ede-dc0d463bfcbe',NULL,'Василь Нечипор','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('9833a990-c2a9-5382-a854-c3d057787190','dbaed5a4-a3b2-5d25-9ede-dc0d463bfcbe',NULL,'Vasyl Nechypor','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('8d447d3a-b9d9-55b7-863a-1ba27ca760dd','dbe5aacb-20e2-5807-8e69-8f8c0c82a26c',NULL,'Анна Чайка','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('ef7d6aa5-f3f9-5d3f-a237-7e445cb39f6e','dbe5aacb-20e2-5807-8e69-8f8c0c82a26c',NULL,'Anna Chaika','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('4bcd675d-689e-5430-a313-b615ac9d338f','32360838-8012-5721-b5ef-ce74f4db7a25',NULL,'Марія Каламон','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('546df29b-d751-5344-9039-3c39cdb3a1da','32360838-8012-5721-b5ef-ce74f4db7a25',NULL,'Mariia Kalamon','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('de9a1e07-63b5-56e3-8324-2e4f76b253b6','6f67086f-2774-574e-859a-140c2b83483b',NULL,'Тома Чайка','Cyrl','uk','canonical_ukrainian','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('9884293f-5ee2-552e-8b1b-5c238243aca2','6f67086f-2774-574e-859a-140c2b83483b',NULL,'Toma Chaika','Latn','uk','latin_alias','proposed','Modern normalized name; historical script is preserved on observations.');
INSERT INTO "name_form" VALUES('a3f24d21-469e-580f-b91d-e620e385b1ce','ce00b340-6224-5564-949d-971dcd94aa0f','d0cef192-d0ab-5470-a164-d0a69afe70bd','Theodorus Necypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('fc04a551-c271-5d22-82d3-6bb77834f0f9','76720c0b-806b-5217-ab35-22e909251177','0c2aff12-1bd2-5cba-8d8d-bfa8da9c5fb8','Alexius Necypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('07271eda-354d-5d73-88b7-0d892bac65ac','dbcf9684-2d85-5c98-853a-1b116556ec80','54215273-05ff-5e96-ab62-ad89dde5a640','Anna Kalamonowa','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('90709223-cc31-5922-a5f0-46afbbefa55f','f99f196d-9b2f-5c33-b642-b09661ff7335','c84e3461-8454-5775-a69f-759a08131f87','Basilius Krupacz','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('530ef785-f7e3-5d03-9968-2f09bd8c31de','bcc92d3c-e21f-540f-91cf-71f0a5c4583c','f2df2904-1d47-5377-9553-5ca676b27c7c','Anna Stebelska','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('5fcb9044-b9e5-5bdf-8e9b-3137e1051798','204c23c4-56d1-5aa0-a886-0a00e252c911','515be739-66c0-596e-ae5a-1e6e7eceee0e','Cosmian Necypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('80b74c2f-f2a1-5a28-9beb-db4eb481356c','76720c0b-806b-5217-ab35-22e909251177','dbaf1779-8cec-5686-8a60-3e5b6a5f290e','Alexius Necypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('ea6b30f8-90ae-5feb-917b-55a75ed212a2','dbcf9684-2d85-5c98-853a-1b116556ec80','6d336b37-ec0e-559c-a4bc-7dcf6ad2791b','Anna Kalamonowa','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('effeed2d-b113-592b-8483-7249dd76cb02','f99f196d-9b2f-5c33-b642-b09661ff7335','3ae2bc40-6740-5fa0-acb8-5cdccdcbf068','Basilius Krupacz','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('f6a3f26a-5a94-5308-8aa8-9b91e8d10f44','15ea4f8d-3cf4-5251-a0e6-1913ea1395d3','df3dfcfb-f581-5c5c-a32f-07fb4766d43f','Maria','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('53514330-1cec-52b4-aa78-cef5b8d0a6e3','807039d0-ef1f-550c-8b55-c17b48bd36c2','28713f45-ef3c-572d-9531-a3520e88481e','Maria Pinczak','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('8a7f78e4-b40b-56e7-9c19-69bdc5b8649c','93049d40-714d-5cdf-b9c5-d2d614455b6c','635200bd-1920-5596-9ff7-42a9e3d56f5b','Pantelemon Pinczak','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('9fc9c90f-75bf-5352-917c-6da6b8aa3afe','122a63b2-1364-51cb-8949-4caaed1b9f87','a50f6af5-22c8-5eca-9e2b-5070584ffc25','Maria Czayka','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('48fe1767-713a-5c1b-9dde-a2c5c03eb948','dbaed5a4-a3b2-5d25-9ede-dc0d463bfcbe','999945f0-4a3b-5cbb-9aab-82c0af24c780','Basilius Necypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('5bc9cb13-d17c-5c02-9569-1de288cc5e50','dbe5aacb-20e2-5807-8e69-8f8c0c82a26c','f1687ab4-b070-5914-91d0-eef3edc40a07','Anna Czayka','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('9db22ca2-57e6-50d2-a10b-a118799b00bf','ce00b340-6224-5564-949d-971dcd94aa0f','9dae885e-1dee-5284-bd5c-e9e83f8c2c7b','Theodorus Necypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('24ab7d7f-7014-5a5a-9678-2af0abcd6015','76720c0b-806b-5217-ab35-22e909251177','26386994-64e0-591c-bc49-216b514e958c','Alexius Necypor','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('cc52d4f3-2e05-5725-a7b0-79de77515b65','32360838-8012-5721-b5ef-ce74f4db7a25','ac435969-032d-509a-8aba-807ff5ae90e8','Maria de progenie Halamon','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('ec1b352f-35b0-57ef-a457-518e8cda2eb3','807039d0-ef1f-550c-8b55-c17b48bd36c2','cebf9081-6001-56c8-8717-b10717dce94b','Maria','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('6116caa2-7971-569b-961a-63418e2b2ec6','93049d40-714d-5cdf-b9c5-d2d614455b6c','79d07535-25ad-50ec-a299-e946de617fa3','Pantaleimon Pinczak','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('0928b25c-5b33-582a-b9ce-57afb2cf3973','122a63b2-1364-51cb-8949-4caaed1b9f87','b956fe15-c5ed-5fb7-9f42-12efd138db8c','Maria de progenie Czayka','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('23089bc2-600c-50ab-b1cd-506d8803b531','8c0ddcb2-a261-5d3b-8ba3-24cc14a45802','cc16dc19-706b-5cf9-8934-9eee77a32273','Lukas [surname unclear]','Latn',NULL,'as_written','observed',NULL);
INSERT INTO "name_form" VALUES('a7b5d03c-66e0-5cd4-a9f1-d3dd93674b04','6f67086f-2774-574e-859a-140c2b83483b','3560eee1-e6b4-549f-bc52-a05bfbba32d1','Thomas Czayka','Latn',NULL,'as_written','observed',NULL);
CREATE TABLE observation (
  id TEXT PRIMARY KEY CHECK(length(id)=36), source_record_id TEXT NOT NULL REFERENCES record(id),
  person_id TEXT NOT NULL REFERENCES person(id), role TEXT NOT NULL, name_as_written TEXT NOT NULL,
  source_script TEXT NOT NULL, age_literal TEXT, notes TEXT,
  UNIQUE(source_record_id,role,id)
);
INSERT INTO "observation" VALUES('16826103-a2ee-5287-b502-7ae6bcc2a94c','1ebd25f5-2b5f-5096-a2ba-9795265863cb','a238782e-8fd7-5703-a25e-0949cc6ebb7f','deceased','Maria Gwozdziaczka','Latn',NULL,'Feminine surname form; age and cause blank.');
INSERT INTO "observation" VALUES('40b74ea5-a4cb-5e72-a913-6edccd467806','30d21b8a-9f77-5ad1-928e-1886c56af09a','7746f483-85ae-54db-a863-2a6a4d425539','deceased','Thatianna Gwozdziaczka','Latn',NULL,'Name letter reading tentative; age/cause blank.');
INSERT INTO "observation" VALUES('838e392b-730c-5158-865e-55e054bda39d','97cec038-a9bc-5184-85e4-f25c443d57c3','6431bda0-8a56-55da-843f-97f34f878b0d','deceased','Marcellus Hruspis','Latn','1','Surname reading tentative.');
INSERT INTO "observation" VALUES('a20f2a68-0be0-5a11-92db-97bc655ab468','12e99619-2238-5e9a-9b90-9b85b3da4b14','91da776e-5e7a-50c0-8faa-fcdcb80a2f2c','deceased','Maria Lesienkowa','Latn','57','Surname reading tentative, compare copy.');
INSERT INTO "observation" VALUES('f244192a-d517-5e55-a12c-b598c26005b3','6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','18628e00-ffba-5c13-a391-a149a284bfc6','deceased','Michael Lesienkow','Latn','79','Surname reading tentative, compare copy.');
INSERT INTO "observation" VALUES('8f03e5af-03bd-5134-8402-269a1e58495c','47105ec2-3ef5-5971-995c-b6cab2b38e50','2aabad51-28d7-5efa-a50d-dbbfc28a16e9','deceased','Joannes Stebelski','Latn','42',NULL);
INSERT INTO "observation" VALUES('e2f28ab4-6d4c-5cbf-b155-443d918cb7f5','6cdf607f-4369-514b-a86e-75b195f11294','1dc2b67e-ea8b-54db-8830-eed2ab99d913','deceased','Gabriel Nieczypor','Latn','96','Age as stated; no inferred lineage.');
INSERT INTO "observation" VALUES('127ca213-ae5f-549f-b2db-56321de94dd8','2ffa5f51-2e5b-55ea-b649-5d833447d0f5','050a8acd-1529-548a-b903-3da19a775126','deceased','Theodor Nieczypor','Latn','17',NULL);
INSERT INTO "observation" VALUES('25749e4b-4c0e-54e9-ad37-08ade8098498','6b047d03-5114-5cc0-90af-30b2980ec3bd','61a98250-497d-513d-b638-19b6f716860e','deceased','Thoma Kapaczyk','Latn','18','Month carried forward from preceding entry; surname tentative.');
INSERT INTO "observation" VALUES('089ff273-9c85-5512-b21f-83022967e0ef','28f35ec6-5010-5a43-91aa-70b2ac4ab026','25079438-95d9-5d6a-b5f2-cd726cf5491c','deceased','Clementius Stebelski','Latn','1/2','Fraction as recorded.');
INSERT INTO "observation" VALUES('b13efbf3-ae77-55c5-a841-d0b4cc360d1f','4a065559-9308-5994-9815-fcb68863f36b','1cff0908-ce0e-540c-87ad-ea99e72f05d8','deceased','Maria Lanowa','Latn','1','Disease spelling approximate; verify.');
INSERT INTO "observation" VALUES('d0cef192-d0ab-5470-a164-d0a69afe70bd','3ec635e5-58b2-5b13-9ef5-0de9222b188b','ce00b340-6224-5564-949d-971dcd94aa0f','child','Theodorus Necypor','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('0c2aff12-1bd2-5cba-8d8d-bfa8da9c5fb8','3ec635e5-58b2-5b13-9ef5-0de9222b188b','76720c0b-806b-5217-ab35-22e909251177','father','Alexius Necypor','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('54215273-05ff-5e96-ab62-ad89dde5a640','3ec635e5-58b2-5b13-9ef5-0de9222b188b','dbcf9684-2d85-5c98-853a-1b116556ec80','mother','Anna Kalamonowa','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('c84e3461-8454-5775-a69f-759a08131f87','3ec635e5-58b2-5b13-9ef5-0de9222b188b','f99f196d-9b2f-5c33-b642-b09661ff7335','godfather','Basilius Krupacz','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('f2df2904-1d47-5377-9553-5ca676b27c7c','3ec635e5-58b2-5b13-9ef5-0de9222b188b','bcc92d3c-e21f-540f-91cf-71f0a5c4583c','godmother','Anna Stebelska','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('515be739-66c0-596e-ae5a-1e6e7eceee0e','22d4a01d-6d28-5b35-8104-3e895c4d4249','204c23c4-56d1-5aa0-a886-0a00e252c911','child','Cosmian Necypor','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('dbaf1779-8cec-5686-8a60-3e5b6a5f290e','22d4a01d-6d28-5b35-8104-3e895c4d4249','76720c0b-806b-5217-ab35-22e909251177','father','Alexius Necypor','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('6d336b37-ec0e-559c-a4bc-7dcf6ad2791b','22d4a01d-6d28-5b35-8104-3e895c4d4249','dbcf9684-2d85-5c98-853a-1b116556ec80','mother','Anna Kalamonowa','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('3ae2bc40-6740-5fa0-acb8-5cdccdcbf068','22d4a01d-6d28-5b35-8104-3e895c4d4249','f99f196d-9b2f-5c33-b642-b09661ff7335','godfather','Basilius Krupacz','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('df3dfcfb-f581-5c5c-a32f-07fb4766d43f','22d4a01d-6d28-5b35-8104-3e895c4d4249','15ea4f8d-3cf4-5251-a0e6-1913ea1395d3','godmother','Maria','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('28713f45-ef3c-572d-9531-a3520e88481e','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','807039d0-ef1f-550c-8b55-c17b48bd36c2','child','Maria Pinczak','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('635200bd-1920-5596-9ff7-42a9e3d56f5b','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','93049d40-714d-5cdf-b9c5-d2d614455b6c','father','Pantelemon Pinczak','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('a50f6af5-22c8-5eca-9e2b-5070584ffc25','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','122a63b2-1364-51cb-8949-4caaed1b9f87','mother','Maria Czayka','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('999945f0-4a3b-5cbb-9aab-82c0af24c780','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','dbaed5a4-a3b2-5d25-9ede-dc0d463bfcbe','godfather','Basilius Necypor','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('f1687ab4-b070-5914-91d0-eef3edc40a07','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','dbe5aacb-20e2-5807-8e69-8f8c0c82a26c','godmother','Anna Czayka','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('9dae885e-1dee-5284-bd5c-e9e83f8c2c7b','94cf76a4-aed9-54ac-8235-d81e7139649a','ce00b340-6224-5564-949d-971dcd94aa0f','groom','Theodorus Necypor','Latn','37',NULL);
INSERT INTO "observation" VALUES('26386994-64e0-591c-bc49-216b514e958c','94cf76a4-aed9-54ac-8235-d81e7139649a','76720c0b-806b-5217-ab35-22e909251177','groom_father','Alexius Necypor','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('ac435969-032d-509a-8aba-807ff5ae90e8','94cf76a4-aed9-54ac-8235-d81e7139649a','32360838-8012-5721-b5ef-ce74f4db7a25','groom_mother','Maria de progenie Halamon','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('cebf9081-6001-56c8-8717-b10717dce94b','94cf76a4-aed9-54ac-8235-d81e7139649a','807039d0-ef1f-550c-8b55-c17b48bd36c2','bride','Maria','Latn','26',NULL);
INSERT INTO "observation" VALUES('79d07535-25ad-50ec-a299-e946de617fa3','94cf76a4-aed9-54ac-8235-d81e7139649a','93049d40-714d-5cdf-b9c5-d2d614455b6c','bride_father','Pantaleimon Pinczak','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('b956fe15-c5ed-5fb7-9f42-12efd138db8c','94cf76a4-aed9-54ac-8235-d81e7139649a','122a63b2-1364-51cb-8949-4caaed1b9f87','bride_mother','Maria de progenie Czayka','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('cc16dc19-706b-5cf9-8934-9eee77a32273','94cf76a4-aed9-54ac-8235-d81e7139649a','8c0ddcb2-a261-5d3b-8ba3-24cc14a45802','witness','Lukas [surname unclear]','Latn',NULL,NULL);
INSERT INTO "observation" VALUES('3560eee1-e6b4-549f-bc52-a05bfbba32d1','94cf76a4-aed9-54ac-8235-d81e7139649a','6f67086f-2774-574e-859a-140c2b83483b','witness','Thomas Czayka','Latn',NULL,NULL);
CREATE TABLE page (
  id TEXT PRIMARY KEY CHECK(length(id)=36), source_id TEXT NOT NULL REFERENCES source(id),
  locator TEXT NOT NULL, canonical_url TEXT NOT NULL, artifact_sha256 TEXT,
  status TEXT NOT NULL CHECK(status IN('pending','partial','transcribed','verified','unreadable','non_record')),
  expected_rows INTEGER CHECK(expected_rows>=0), notes TEXT,
  UNIQUE(source_id,locator)
);
INSERT INTO "page" VALUES('f095f239-0405-5faf-833f-c7d6294f7a18','9312e4d5-848e-5c07-a3e2-9f2ef06cad57','PDF page 6','https://kamenyar.info/wp-content/uploads/2025/01/pdf24_2-18-stysnuto.pdf#page=6','b0fbe5ec14f92e9bec331341aa53b6daecd48fdd87ebf75b1368192f8e80809a','partial',11,'Right-hand register; left is blank printed form; year 1785. Village/locality not explicit on individual rows. All 11 rows captured; source-field review, literal name spellings, calendar and Cyrillic normalization require verification before verified release.');
INSERT INTO "page" VALUES('2e7131b0-70b5-51ff-859a-83f9c9bc788d','222e93a1-f007-50bb-bc57-e19be044e22f','PDF page 16','https://kamenyar.info/wp-content/uploads/2025/01/2-23-stysneno.pdf#page=16','0d5e6b82afb3e58b3c88d0808cdec7b2b4b8a52cfb36667378e014fad856f067','partial',NULL,'Selected source-reviewed row; full page not transcribed yet.');
INSERT INTO "page" VALUES('14b0049f-9bab-527e-88f2-40b363b31296','222e93a1-f007-50bb-bc57-e19be044e22f','PDF page 5','https://kamenyar.info/wp-content/uploads/2025/01/2-23-stysneno.pdf#page=5','0d5e6b82afb3e58b3c88d0808cdec7b2b4b8a52cfb36667378e014fad856f067','partial',NULL,'Selected source-reviewed row; full page not transcribed yet.');
INSERT INTO "page" VALUES('4f705037-0382-5993-9dab-49ca53f76a40','6850d5a0-04e1-5c39-a308-b70003125328','Image 4474','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011722','6f6a0a3ed4099b9914c387558fc5a549baf584db4ff6ecc7c1df565daa981ae7','partial',NULL,'Selected source-reviewed row; full page not transcribed yet.');
INSERT INTO "page" VALUES('e623d6f5-c99b-52f9-8c70-1b2f6977bd5c','22950487-c2cb-5564-a89c-aac52559200e','PDF page 47','https://kamenyar.info/wp-content/uploads/2025/01/pdf24_2-19-stysneno.pdf#page=47','c27cf0da6664848807318bfce63e2c1502120b3655424a967ea18c278211da55','partial',NULL,'Selected source-reviewed row; full page not transcribed yet.');
CREATE TABLE person (
  id TEXT PRIMARY KEY CHECK(length(id)=36), created_at TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN('provisional','reconciled','redirected')),
  redirected_to TEXT REFERENCES person(id), CHECK(redirected_to IS NULL OR redirected_to<>id)
);
INSERT INTO "person" VALUES('a238782e-8fd7-5703-a25e-0949cc6ebb7f','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('7746f483-85ae-54db-a863-2a6a4d425539','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('6431bda0-8a56-55da-843f-97f34f878b0d','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('91da776e-5e7a-50c0-8faa-fcdcb80a2f2c','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('18628e00-ffba-5c13-a391-a149a284bfc6','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('2aabad51-28d7-5efa-a50d-dbbfc28a16e9','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('1dc2b67e-ea8b-54db-8830-eed2ab99d913','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('050a8acd-1529-548a-b903-3da19a775126','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('61a98250-497d-513d-b638-19b6f716860e','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('25079438-95d9-5d6a-b5f2-cd726cf5491c','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('1cff0908-ce0e-540c-87ad-ea99e72f05d8','2026-12-28T17:47:30.877193+00:00','provisional',NULL);
INSERT INTO "person" VALUES('ce00b340-6224-5564-949d-971dcd94aa0f','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('76720c0b-806b-5217-ab35-22e909251177','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('dbcf9684-2d85-5c98-853a-1b116556ec80','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('f99f196d-9b2f-5c33-b642-b09661ff7335','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('bcc92d3c-e21f-540f-91cf-71f0a5c4583c','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('204c23c4-56d1-5aa0-a886-0a00e252c911','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('15ea4f8d-3cf4-5251-a0e6-1913ea1395d3','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('807039d0-ef1f-550c-8b55-c17b48bd36c2','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('93049d40-714d-5cdf-b9c5-d2d614455b6c','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('122a63b2-1364-51cb-8949-4caaed1b9f87','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('dbaed5a4-a3b2-5d25-9ede-dc0d463bfcbe','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('dbe5aacb-20e2-5807-8e69-8f8c0c82a26c','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('32360838-8012-5721-b5ef-ce74f4db7a25','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('8c0ddcb2-a261-5d3b-8ba3-24cc14a45802','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
INSERT INTO "person" VALUES('6f67086f-2774-574e-859a-140c2b83483b','2026-12-28T17:55:11.615683+00:00','provisional',NULL);
CREATE TABLE record (
  id TEXT PRIMARY KEY CHECK(length(id)=36), page_id TEXT NOT NULL REFERENCES page(id),
  row_locator TEXT NOT NULL, record_type TEXT NOT NULL, exact_transcription TEXT NOT NULL,
  source_script TEXT NOT NULL, confidence TEXT NOT NULL CHECK(confidence IN('clear','qualified','uncertain')),
  notes TEXT, UNIQUE(page_id,row_locator)
);
INSERT INTO "record" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','f095f239-0405-5faf-833f-c7d6294f7a18','right row 1','death','D 12 Januarii | 7 | Maria Gwozdziaczka | [blank] | [blank]','Latn','qualified','Feminine surname form; age and cause blank.');
INSERT INTO "record" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','f095f239-0405-5faf-833f-c7d6294f7a18','right row 2','death','D 13 Januarii | 7 | Thatianna Gwozdziaczka | [blank] | [blank]','Latn','qualified','Name letter reading tentative; age/cause blank.');
INSERT INTO "record" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','f095f239-0405-5faf-833f-c7d6294f7a18','right row 3','death','D 9 Martii | 88 | Marcellus Hruspis | 1 | [blank]','Latn','qualified','Surname reading tentative.');
INSERT INTO "record" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','f095f239-0405-5faf-833f-c7d6294f7a18','right row 4','death','D 13 Martii | 14 | Maria Lesienkowa | 57 | Temporanea','Latn','qualified','Surname reading tentative, compare copy.');
INSERT INTO "record" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','f095f239-0405-5faf-833f-c7d6294f7a18','right row 5','death','D 18 Martii | 14 | Michael Lesienkow | 79 | Temporanea','Latn','qualified','Surname reading tentative, compare copy.');
INSERT INTO "record" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','f095f239-0405-5faf-833f-c7d6294f7a18','right row 6','death','D 21 Martii | 18 | Joannes Stebelski | 42 | Consueta','Latn','clear',NULL);
INSERT INTO "record" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','f095f239-0405-5faf-833f-c7d6294f7a18','right row 7','death','D 6 Aprilis | 65 | Gabriel Nieczypor | 96 | Temporanea','Latn','clear','Age as stated; no inferred lineage.');
INSERT INTO "record" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','f095f239-0405-5faf-833f-c7d6294f7a18','right row 8','death','D 9 Maji | 62 | Theodor Nieczypor | 17 | [blank]','Latn','clear',NULL);
INSERT INTO "record" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','f095f239-0405-5faf-833f-c7d6294f7a18','right row 9','death','D 22 | 52 | Thoma Kapaczyk | 18 | per Constipationem','Latn','qualified','Month carried forward from preceding entry; surname tentative.');
INSERT INTO "record" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','f095f239-0405-5faf-833f-c7d6294f7a18','right row 10','death','D 24 Junii | 44 | Clementius Stebelski | 1/2 | [blank]','Latn','clear','Fraction as recorded.');
INSERT INTO "record" VALUES('4a065559-9308-5994-9815-fcb68863f36b','f095f239-0405-5faf-833f-c7d6294f7a18','right row 11','death','D 19 Julii | 68 | Maria Lanowa | 1 | per disenteriam seu dolore ventris','Latn','qualified','Disease spelling approximate; verify.');
INSERT INTO "record" VALUES('3ec635e5-58b2-5b13-9ef5-0de9222b188b','2e7131b0-70b5-51ff-859a-83f9c9bc788d','left row 3','birth','18 June | 65 | Theodorus | Alexius Necypor | Anna Kalamonowa | Basilius Krupacz | Anna Stebelska','Latn','qualified','Selected source transcription; born and baptized same day, certificate extract noted 1860 no.13.');
INSERT INTO "record" VALUES('22d4a01d-6d28-5b35-8104-3e895c4d4249','14b0049f-9bab-527e-88f2-40b363b31296','right bottom row','birth','November | 65 | Cosmian | Alexius Necypor | Anna Kalamonowa | Basilius Krupacz | Maria','Latn','qualified','Day uncertain, surname of godmother unclear; same parents and house number as 1824 entry, parent identities provisionally reconciled.');
INSERT INTO "record" VALUES('33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','4f705037-0382-5993-9dab-49ca53f76a40','left row 2','birth','Maria Pinczak | Pantelemon Pinczak | Maria Czayka | Basilius Necypor | Anna Czayka','Latn','qualified','Original archived historical copy, selected source transcription.');
INSERT INTO "record" VALUES('94cf76a4-aed9-54ac-8235-d81e7139649a','e623d6f5-c99b-52f9-8c70-1b2f6977bd5c','right row 2','marriage','Theodorus Necypor 37 | Alexius Necypor | Maria de progenie Halamon | Maria 26 | Pantaleimon Pinczak | Maria de progenie Czayka | Lukas [unclear] | Thomas Czayka','Latn','qualified','Birth and marriage names, ages and father correspond; groom mother given name conflicts with Anna in birth record, preserve as separate unresolved identity.');
CREATE TABLE record_field (
  record_id TEXT NOT NULL REFERENCES record(id), field_key TEXT NOT NULL,
  value_as_written TEXT, value_normalized TEXT, verification TEXT NOT NULL CHECK(verification IN('clear','qualified','uncertain','blank','not_applicable')),
  notes TEXT, PRIMARY KEY(record_id,field_key)
);
INSERT INTO "record_field" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','date','D 12 Januarii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','house_number','7','7','clear',NULL);
INSERT INTO "record_field" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','name','Maria Gwozdziaczka',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','sex','1 under Foemina','female','clear',NULL);
INSERT INTO "record_field" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','age',NULL,NULL,'blank',NULL);
INSERT INTO "record_field" VALUES('1ebd25f5-2b5f-5096-a2ba-9795265863cb','cause',NULL,NULL,'blank',NULL);
INSERT INTO "record_field" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','date','D 13 Januarii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','house_number','7','7','clear',NULL);
INSERT INTO "record_field" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','name','Thatianna Gwozdziaczka',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','sex','1 under Foemina','female','clear',NULL);
INSERT INTO "record_field" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','age',NULL,NULL,'blank',NULL);
INSERT INTO "record_field" VALUES('30d21b8a-9f77-5ad1-928e-1886c56af09a','cause',NULL,NULL,'blank',NULL);
INSERT INTO "record_field" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','date','D 9 Martii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','house_number','88','88','clear',NULL);
INSERT INTO "record_field" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','name','Marcellus Hruspis',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','sex','1 under Mas','male','clear',NULL);
INSERT INTO "record_field" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','age','1',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('97cec038-a9bc-5184-85e4-f25c443d57c3','cause',NULL,NULL,'blank',NULL);
INSERT INTO "record_field" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','date','D 13 Martii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','house_number','14','14','clear',NULL);
INSERT INTO "record_field" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','name','Maria Lesienkowa',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','sex','1 under Foemina','female','clear',NULL);
INSERT INTO "record_field" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','age','57',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('12e99619-2238-5e9a-9b90-9b85b3da4b14','cause','Temporanea',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','date','D 18 Martii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','house_number','14','14','clear',NULL);
INSERT INTO "record_field" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','name','Michael Lesienkow',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','sex','1 under Mas','male','clear',NULL);
INSERT INTO "record_field" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','age','79',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6b6d9ec2-d506-548e-ab7d-8e2ded2c61b5','cause','Temporanea',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','date','D 21 Martii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','house_number','18','18','clear',NULL);
INSERT INTO "record_field" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','name','Joannes Stebelski',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','sex','1 under Mas','male','clear',NULL);
INSERT INTO "record_field" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','age','42',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('47105ec2-3ef5-5971-995c-b6cab2b38e50','cause','Consueta',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','date','D 6 Aprilis',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','house_number','65','65','clear',NULL);
INSERT INTO "record_field" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','name','Gabriel Nieczypor',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','sex','1 under Mas','male','clear',NULL);
INSERT INTO "record_field" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','age','96',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6cdf607f-4369-514b-a86e-75b195f11294','cause','Temporanea',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','date','D 9 Maji',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','house_number','62','62','clear',NULL);
INSERT INTO "record_field" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','name','Theodor Nieczypor',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','sex','1 under Mas','male','clear',NULL);
INSERT INTO "record_field" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','age','17',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('2ffa5f51-2e5b-55ea-b649-5d833447d0f5','cause',NULL,NULL,'blank',NULL);
INSERT INTO "record_field" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','date','D 22',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','house_number','52','52','clear',NULL);
INSERT INTO "record_field" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','name','Thoma Kapaczyk',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','sex','1 under Mas','male','clear',NULL);
INSERT INTO "record_field" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','age','18',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('6b047d03-5114-5cc0-90af-30b2980ec3bd','cause','per Constipationem',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','date','D 24 Junii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','house_number','44','44','clear',NULL);
INSERT INTO "record_field" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','name','Clementius Stebelski',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','sex','1 under Mas','male','clear',NULL);
INSERT INTO "record_field" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','age','1/2',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('28f35ec6-5010-5a43-91aa-70b2ac4ab026','cause',NULL,NULL,'blank',NULL);
INSERT INTO "record_field" VALUES('4a065559-9308-5994-9815-fcb68863f36b','date','D 19 Julii',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('4a065559-9308-5994-9815-fcb68863f36b','house_number','68','68','clear',NULL);
INSERT INTO "record_field" VALUES('4a065559-9308-5994-9815-fcb68863f36b','name','Maria Lanowa',NULL,'qualified',NULL);
INSERT INTO "record_field" VALUES('4a065559-9308-5994-9815-fcb68863f36b','religion','1 under Catholica','Catholic','clear',NULL);
INSERT INTO "record_field" VALUES('4a065559-9308-5994-9815-fcb68863f36b','sex','1 under Foemina','female','clear',NULL);
INSERT INTO "record_field" VALUES('4a065559-9308-5994-9815-fcb68863f36b','age','1',NULL,'clear',NULL);
INSERT INTO "record_field" VALUES('4a065559-9308-5994-9815-fcb68863f36b','cause','per disenteriam seu dolore ventris',NULL,'qualified',NULL);
CREATE TABLE relationship_assertion (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  subject_person_id TEXT NOT NULL REFERENCES person(id), predicate TEXT NOT NULL,
  object_person_id TEXT NOT NULL REFERENCES person(id),
  event_id TEXT REFERENCES event(id), record_id TEXT NOT NULL REFERENCES record(id),
  status TEXT NOT NULL CHECK(status IN('observed','hypothesis','confirmed','rejected')),
  notes TEXT
);
INSERT INTO "relationship_assertion" VALUES('d8164f93-e2fe-5f21-a1be-0d660cf29502','76720c0b-806b-5217-ab35-22e909251177','father_of','ce00b340-6224-5564-949d-971dcd94aa0f','56c97b7c-e019-539a-931d-3bf59d906224','3ec635e5-58b2-5b13-9ef5-0de9222b188b','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('1a695756-e0e9-5ae9-87d6-54ca2ce65f1b','dbcf9684-2d85-5c98-853a-1b116556ec80','mother_of','ce00b340-6224-5564-949d-971dcd94aa0f','56c97b7c-e019-539a-931d-3bf59d906224','3ec635e5-58b2-5b13-9ef5-0de9222b188b','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('14ec8f7d-8951-50e3-b7ec-f31a580c4b22','f99f196d-9b2f-5c33-b642-b09661ff7335','godfather_of','ce00b340-6224-5564-949d-971dcd94aa0f','56c97b7c-e019-539a-931d-3bf59d906224','3ec635e5-58b2-5b13-9ef5-0de9222b188b','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('76b88e65-32dc-525c-b2ef-226b1a35b174','bcc92d3c-e21f-540f-91cf-71f0a5c4583c','godmother_of','ce00b340-6224-5564-949d-971dcd94aa0f','56c97b7c-e019-539a-931d-3bf59d906224','3ec635e5-58b2-5b13-9ef5-0de9222b188b','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('367bf085-beda-54c4-aaaa-9ea850e05a2c','76720c0b-806b-5217-ab35-22e909251177','father_of','204c23c4-56d1-5aa0-a886-0a00e252c911','6e789258-81c7-5f0a-b78d-f6a6a37d81f1','22d4a01d-6d28-5b35-8104-3e895c4d4249','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('013f78cd-bf1c-5981-a142-72c6a3c2b7e7','dbcf9684-2d85-5c98-853a-1b116556ec80','mother_of','204c23c4-56d1-5aa0-a886-0a00e252c911','6e789258-81c7-5f0a-b78d-f6a6a37d81f1','22d4a01d-6d28-5b35-8104-3e895c4d4249','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('e50d9872-6690-54ea-8575-67ddd3f425ec','f99f196d-9b2f-5c33-b642-b09661ff7335','godfather_of','204c23c4-56d1-5aa0-a886-0a00e252c911','6e789258-81c7-5f0a-b78d-f6a6a37d81f1','22d4a01d-6d28-5b35-8104-3e895c4d4249','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('ba3bfaa0-acc3-56b9-aaba-4d4e3ed0d274','15ea4f8d-3cf4-5251-a0e6-1913ea1395d3','godmother_of','204c23c4-56d1-5aa0-a886-0a00e252c911','6e789258-81c7-5f0a-b78d-f6a6a37d81f1','22d4a01d-6d28-5b35-8104-3e895c4d4249','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('63a47f78-a8a3-5d9c-8e5f-9c559cde5d31','93049d40-714d-5cdf-b9c5-d2d614455b6c','father_of','807039d0-ef1f-550c-8b55-c17b48bd36c2','2f015489-0d76-5a51-8d97-308aef4f26c2','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('6db4347a-057d-5473-8999-c9ffa058fcc7','122a63b2-1364-51cb-8949-4caaed1b9f87','mother_of','807039d0-ef1f-550c-8b55-c17b48bd36c2','2f015489-0d76-5a51-8d97-308aef4f26c2','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('52594ff3-2056-5605-a329-c4b502c9b39e','dbaed5a4-a3b2-5d25-9ede-dc0d463bfcbe','godfather_of','807039d0-ef1f-550c-8b55-c17b48bd36c2','2f015489-0d76-5a51-8d97-308aef4f26c2','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('ad1f5a7a-e066-5399-99fb-6229e36ddb3f','dbe5aacb-20e2-5807-8e69-8f8c0c82a26c','godmother_of','807039d0-ef1f-550c-8b55-c17b48bd36c2','2f015489-0d76-5a51-8d97-308aef4f26c2','33fc2758-5d5b-5d2a-b844-2bc2e09d55a4','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('92251f28-c467-55ae-a72b-8351d6b1e992','ce00b340-6224-5564-949d-971dcd94aa0f','spouse_of','807039d0-ef1f-550c-8b55-c17b48bd36c2','19d18fd1-c5bf-5030-bfae-caafa3e5371f','94cf76a4-aed9-54ac-8235-d81e7139649a','confirmed','Corroborating birth ages, names, parent records and marriage; preserve conflicting groom maternal claim separately.');
INSERT INTO "relationship_assertion" VALUES('5a62efd7-7d70-5ae8-9f8f-1a22b0c48c29','76720c0b-806b-5217-ab35-22e909251177','father_of','ce00b340-6224-5564-949d-971dcd94aa0f','19d18fd1-c5bf-5030-bfae-caafa3e5371f','94cf76a4-aed9-54ac-8235-d81e7139649a','observed',NULL);
INSERT INTO "relationship_assertion" VALUES('7d2ee67d-3397-5749-b5a3-2a03ed42bdc3','32360838-8012-5721-b5ef-ce74f4db7a25','mother_of','ce00b340-6224-5564-949d-971dcd94aa0f','19d18fd1-c5bf-5030-bfae-caafa3e5371f','94cf76a4-aed9-54ac-8235-d81e7139649a','hypothesis','As stated in marriage; conflicts with birth naming Anna. Do not resolve silently.');
CREATE TABLE schema_version(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
INSERT INTO "schema_version" VALUES(1,'2026-12-28T17:47:30.877193+00:00');
CREATE TABLE source (
  id TEXT PRIMARY KEY CHECK(length(id)=36), archive_ref TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL, canonical_url TEXT NOT NULL, artifact_sha256 TEXT,
  edition_kind TEXT NOT NULL CHECK(edition_kind IN('original','certified_copy','index','other')),
  source_script TEXT, rights_note TEXT NOT NULL DEFAULT 'Review before publication'
);
INSERT INTO "source" VALUES('9312e4d5-848e-5c07-a3e2-9f2ef06cad57','Voloshcha school museum 2-18','Voloshcha register of deaths 1785–1827','https://kamenyar.info/wp-content/uploads/2025/01/pdf24_2-18-stysnuto.pdf','b0fbe5ec14f92e9bec331341aa53b6daecd48fdd87ebf75b1368192f8e80809a','original','Latn','Review before publication');
INSERT INTO "source" VALUES('222e93a1-f007-50bb-bc57-e19be044e22f','Voloshcha museum 2-23','Births 1821–1834','https://kamenyar.info/wp-content/uploads/2025/01/2-23-stysneno.pdf','0d5e6b82afb3e58b3c88d0808cdec7b2b4b8a52cfb36667378e014fad856f067','original','Latn','Link to holding institution; no original image redistribution.');
INSERT INTO "source" VALUES('6850d5a0-04e1-5c39-a308-b70003125328','TsDIAL 201/4a/954','Voloshcha and Mainicz, births 1831–1842','https://archium.tsdial.archives.gov.ua/file-viewer/138213','6f6a0a3ed4099b9914c387558fc5a549baf584db4ff6ecc7c1df565daa981ae7','certified_copy','Latn','Link to holding institution; no original image redistribution.');
INSERT INTO "source" VALUES('22950487-c2cb-5564-a89c-aac52559200e','Voloshcha museum 2-19','Marriages 1835–1862','https://kamenyar.info/wp-content/uploads/2025/01/pdf24_2-19-stysneno.pdf','c27cf0da6664848807318bfce63e2c1502120b3655424a967ea18c278211da55','original','Latn','Link to holding institution; no original image redistribution.');
CREATE INDEX obs_person_idx ON observation(person_id);
CREATE INDEX name_lookup_idx ON name_form(name);
CREATE INDEX event_date_idx ON event(date_normalized);
CREATE VIEW graph_edges AS
SELECT p.person_id AS source, 'participates:'||ep.role AS predicate, ep.event_id AS target, p.source_record_id AS evidence, 'observed' AS status
FROM event_participation ep JOIN observation p ON p.id=ep.observation_id
UNION ALL SELECT subject_person_id, predicate, object_person_id, record_id, status FROM relationship_assertion;
COMMIT;
