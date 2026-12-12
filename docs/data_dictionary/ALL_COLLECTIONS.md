# Data dictionary - all collections (generated)

Generated from `data/profile/schema_profile.json` (profile run 2026-12-09T13:23:57.304427Z, db `truestates_staging`).
Do not edit by hand: re-run `scripts/01_profile_schema.py` then `scripts/03_build_data_dictionary.py`.
The curated, PRD-oriented dictionary is `docs/05_DATA_DICTIONARY.md`.

Columns: field path (`[]` = array element), BSON types seen, fill rate = share of sampled docs where the field is non-empty, enum values (only for categorical, non-PII fields).

## Index

- **CRM - organisation & people**: [organizations](#organizations) (41), [users](#users) (204), [hierarchynodes](#hierarchynodes) (19), [profiles](#profiles) (33), [roles](#roles) (14), [licenses](#licenses) (3), [contacts](#contacts) (86), [accounts](#accounts) (63), [contact_user_map](#contact_user_map) (32), [agencypublicprofiles](#agencypublicprofiles) (39), [publicdirectoryentries](#publicdirectoryentries) (117), [brokerregistrations](#brokerregistrations) (4)
- **CRM - leads, activity, pipeline**: [leads](#leads) (473), [activities](#activities) (221), [tasks](#tasks) (77), [appointments](#appointments) (44), [opportunities](#opportunities) (138), [opportunityteammembers](#opportunityteammembers) (339), [offers](#offers) (69), [requirements](#requirements) (18), [leadassignmentrules](#leadassignmentrules) (3), [assignmentlogs](#assignmentlogs) (12), [dealmatches](#dealmatches) (41), [cobrokeagreements](#cobrokeagreements) (11), [exchangelistings](#exchangelistings) (37)
- **CRM - deals, commission, targets**: [salesorders](#salesorders) (91), [commissions](#commissions) (4), [icmtransactions](#icmtransactions) (56), [icmstatements](#icmstatements) (10), [icmpayoutbatches](#icmpayoutbatches) (9), [commissionplanversions](#commissionplanversions) (63), [commissionplanassignments](#commissionplanassignments) (41), [kpitargets](#kpitargets) (58), [paymentinstallments](#paymentinstallments) (174), [receipts](#receipts) (124), [taxinvoices](#taxinvoices) (11), [contracts](#contracts) (53)
- **Inventory - supply**: [units](#units) (1409), [projects](#projects) (453), [developers](#developers) (74), [buildings](#buildings) (130), [amenities](#amenities) (125), [unitdrafts](#unitdrafts) (5), [listingimportjobs](#listingimportjobs) (16), [listingimportrows](#listingimportrows) (746), [listingexternalrefs](#listingexternalrefs) (9)
- **Location**: [locationnodes](#locationnodes) (421), [locationreviewitems](#locationreviewitems) (209), [countries](#countries) (3), [states](#states) (17), [nearbyplacescaches](#nearbyplacescaches) (61)
- **Portal behaviour**: [unitevents](#unitevents) (305), [wishlists](#wishlists) (96), [suggestlogs](#suggestlogs) (64), [savedsearches](#savedsearches) (0), [listingappearanceevents](#listingappearanceevents) (4264), [listingappearanceobservations](#listingappearanceobservations) (544), [listingfairnesstelemetries](#listingfairnesstelemetries) (363), [chatmessages](#chatmessages) (266), [savedblogs](#savedblogs) (9), [landingpages](#landingpages) (40)
- **In-house intelligence (cached outputs)**: [priceforecasts](#priceforecasts) (818), [areatrends](#areatrends) (194), [marketinsightsnapshots](#marketinsightsnapshots) (659), [marketinsightrefreshstatuses](#marketinsightrefreshstatuses) (9), [agencyareasnapshots](#agencyareasnapshots) (340), [agencyinventorysnapshots](#agencyinventorysnapshots) (39)
- **Marketing**: [campaigns](#campaigns) (1), [audiences](#audiences) (1), [advertisements](#advertisements) (0), [marketingconnectorconfigs](#marketingconnectorconfigs) (0), [emailtemplates](#emailtemplates) (2), [outboundmessages](#outboundmessages) (22), [messageevents](#messageevents) (36)
- **Platform telemetry**: [productevents](#productevents) (1221), [apirequestlogs](#apirequestlogs) (791), [integrations](#integrations) (7), [notifications](#notifications) (2809)
- **Other / platform (not PRD-relevant)**: [_migration_report](#_migration_report) (94), [_migration_user_roles_backup](#_migration_user_roles_backup) (96), [agencyleadreportruns](#agencyleadreportruns) (0), [agencyleadreports](#agencyleadreports) (0), [announcementreceipts](#announcementreceipts) (25), [announcements](#announcements) (8), [apikeys](#apikeys) (12), [approvaldelegations](#approvaldelegations) (0), [approvalprocesses](#approvalprocesses) (313), [approvalrequests](#approvalrequests) (124), [areawatchlists](#areawatchlists) (0), [assetattachments](#assetattachments) (0), [assetcategories](#assetcategories) (0), [assetcustomfields](#assetcustomfields) (1), [assetlifecycleevents](#assetlifecycleevents) (12), [assetmaintenancerecords](#assetmaintenancerecords) (0), [assets](#assets) (4), [assetstatusdefinitions](#assetstatusdefinitions) (0), [attendances](#attendances) (24), [auditlogs](#auditlogs) (18), [billingsettings](#billingsettings) (1), [blogs](#blogs) (10), [brokerportalconfigs](#brokerportalconfigs) (3), [campaignrecipients](#campaignrecipients) (0), [cases](#cases) (14), [channelsuppressions](#channelsuppressions) (3), [cobrokesettlementaccesses](#cobrokesettlementaccesses) (28), [cobrokesettlements](#cobrokesettlements) (2), [commissionassignmentrules](#commissionassignmentrules) (1), [commissionconfigaudits](#commissionconfigaudits) (234), [commissionplanacceptances](#commissionplanacceptances) (2), [commissionplanrules](#commissionplanrules) (208), [commissionrulelibraries](#commissionrulelibraries) (134), [commissionrules](#commissionrules) (0), [commissionsalesteams](#commissionsalesteams) (0), [commissionstatements](#commissionstatements) (0), [companydocuments](#companydocuments) (0), [connectoroauthstates](#connectoroauthstates) (0), [connectorsynclogs](#connectorsynclogs) (0), [connectorwebhookevents](#connectorwebhookevents) (0), [consentlogs](#consentlogs) (12), [contact_fk_remap_journal](#contact_fk_remap_journal) (23), [contactaccountrelationships](#contactaccountrelationships) (0), [contractitems](#contractitems) (0), [contractoffers](#contractoffers) (23), [counters](#counters) (28), [courses](#courses) (0), [creditledgers](#creditledgers) (639), [creditpackages](#creditpackages) (9), [creditpricings](#creditpricings) (1), [creditrollovers](#creditrollovers) (0), [crmlistpreferences](#crmlistpreferences) (36), [crmsavedviews](#crmsavedviews) (4), [currencies](#currencies) (50), [customobjectdefinitions](#customobjectdefinitions) (0), [customsubscriptions](#customsubscriptions) (21), [dashboards](#dashboards) (14), [deletedrecords](#deletedrecords) (69), [discounts](#discounts) (1), [documentTypes](#documenttypes) (20), [documentrenderjobs](#documentrenderjobs) (1), [documents](#documents) (0), [documentsequences](#documentsequences) (0), [documenttemplates](#documenttemplates) (6), [duplicaterules](#duplicaterules) (6), [duplicatesets](#duplicatesets) (1), [emailsuppressions](#emailsuppressions) (0), [employeeprofiles](#employeeprofiles) (1), [enrollments](#enrollments) (0), [events](#events) (7), [exchangeagencystats](#exchangeagencystats) (2), [exchangedisputes](#exchangedisputes) (0), [exchangesettings](#exchangesettings) (2), [failedleadimports](#failedleadimports) (0), [failedlistingimports](#failedlistingimports) (0), [features](#features) (27), [feedpostreceipts](#feedpostreceipts) (10), [feedposts](#feedposts) (3), [fieldpolicies](#fieldpolicies) (2), [financeconnectorconfigs](#financeconnectorconfigs) (0), [generateddocuments](#generateddocuments) (2), [genericformdatas](#genericformdatas) (18), [helpdesktickets](#helpdesktickets) (0), [holidays](#holidays) (5), [hrservicerequests](#hrservicerequests) (36), [icmawards](#icmawards) (0), [icmbiattainmentsnapshots](#icmbiattainmentsnapshots) (0), [icmbiexportartifacts](#icmbiexportartifacts) (0), [icmbiexportchunks](#icmbiexportchunks) (0), [icmcalculationbatches](#icmcalculationbatches) (0), [icmcalculationjobs](#icmcalculationjobs) (20), [icmcalculationruns](#icmcalculationruns) (20), [icmdisputes](#icmdisputes) (0), [icmevidences](#icmevidences) (54), [icmexternalmetricdefinitions](#icmexternalmetricdefinitions) (1), [icmexternalmetrics](#icmexternalmetrics) (1), [icmincentiveconfigs](#icmincentiveconfigs) (0), [icminteragencybalances](#icminteragencybalances) (3), [icmperiodcloseruns](#icmperiodcloseruns) (2), [icmperiodcredits](#icmperiodcredits) (0), [icmperiods](#icmperiods) (1), [icmreleaseevents](#icmreleaseevents) (4), [icmsettlementconfigs](#icmsettlementconfigs) (2), [icmsplittemplates](#icmsplittemplates) (0), [idempotencyrecords](#idempotencyrecords) (0), [issuecounters](#issuecounters) (13), [issues](#issues) (5), [joblocks](#joblocks) (101), [kpibrackets](#kpibrackets) (0), [landingguides](#landingguides) (0), [landingredirects](#landingredirects) (0), [landingsettings](#landingsettings) (1), [leavebalances](#leavebalances) (10), [leaverequests](#leaverequests) (18), [listingfeedsessions](#listingfeedsessions) (0), [listingfeedsynclogs](#listingfeedsynclogs) (0), [listingimportconnectors](#listingimportconnectors) (0), [listingimporttemplates](#listingimporttemplates) (0), [matchjobs](#matchjobs) (0), [mediaassets](#mediaassets) (345), [mediacopies](#mediacopies) (0), [notes](#notes) (0), [notificationpreferences](#notificationpreferences) (7), [objectcustomfields](#objectcustomfields) (10), [objectmetadataoverrides](#objectmetadataoverrides) (0), [outboundjobs](#outboundjobs) (0), [packageinstalls](#packageinstalls) (0), [packages](#packages) (0), [partnerinvitations](#partnerinvitations) (0), [partnerratelimits](#partnerratelimits) (0), [payrolljobs](#payrolljobs) (0), [payrolloperationitems](#payrolloperationitems) (0), [payrolloperations](#payrolloperations) (0), [payrollruns](#payrollruns) (0), [performancereviews](#performancereviews) (0), [permissions](#permissions) (271), [permissionsets](#permissionsets) (18), [personaccounts](#personaccounts) (0), [planitems](#planitems) (6), [planoffers](#planoffers) (0), [productreleases](#productreleases) (2), [productreleasestates](#productreleasestates) (26), [promotions](#promotions) (0), [publicdirectorydirties](#publicdirectorydirties) (0), [publicgroups](#publicgroups) (0), [pushsubscriptions](#pushsubscriptions) (0), [recordfiles](#recordfiles) (139), [recordshares](#recordshares) (37), [refreshtokens](#refreshtokens) (1885), [rentals](#rentals) (0), [reportfolders](#reportfolders) (5), [reports](#reports) (67), [requirementdismissals](#requirementdismissals) (0), [roisnapshots](#roisnapshots) (0), [salaryslips](#salaryslips) (0), [salescloudconfigs](#salescloudconfigs) (6), [salesorderconfigs](#salesorderconfigs) (38), [sendingdomains](#sendingdomains) (1), [seopages](#seopages) (2), [sequenceenrollments](#sequenceenrollments) (0), [sequences](#sequences) (1), [sharingrules](#sharingrules) (1), [sharingsettings](#sharingsettings) (197), [slapolicies](#slapolicies) (0), [subscriptions](#subscriptions) (3), [systemconfigs](#systemconfigs) (15), [templateblocks](#templateblocks) (0), [templatefolders](#templatefolders) (0), [upgraderequests](#upgraderequests) (0), [usagerecords](#usagerecords) (0), [userpermissionsets](#userpermissionsets) (63), [validationrules](#validationrules) (460), [viewingsettings](#viewingsettings) (0), [webhookdeliveries](#webhookdeliveries) (0), [webhookendpoints](#webhookendpoints) (0), [webhookevents](#webhookevents) (4), [wellnessresources](#wellnessresources) (0), [whatsappconfigs](#whatsappconfigs) (0), [whatsappconversations](#whatsappconversations) (0), [whatsappmessages](#whatsappmessages) (0), [workflowruns](#workflowruns) (40), [workflows](#workflows) (7), [workflowschedules](#workflowschedules) (0), [workspacehandoffs](#workspacehandoffs) (0), [workspacehosts](#workspacehosts) (1)

## CRM - organisation & people

### organizations

41 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accountType` | string | 100% | broker_agency |
| `allowInternalImpersonation` | bool | 12% |  |
| `attendanceCorrectionLimitPerMonth` | int | 22% |  |
| `bank` | object | 5% |  |
| `bank.name` | string | 5% |  |
| `basic` | object | 88% |  |
| `basic.city` | string | 83% | DUBAI, Dubai, MYSORE, Bangalore |
| `basic.country` | string | 83% |  |
| `basic.email` | string | 83% |  |
| `basic.phone` | string | 85% |  |
| `basic.region` | string | 5% |  |
| `commissionLineApprovalDefault` | string | 2% |  |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-12-03 |
| `createdBy` | objectId | 100% |  |
| `creditBalance` | int | 100% |  |
| `creditReserved` | int | 100% |  |
| `description` | string | 83% |  |
| `expenseApproverId` | objectId | 2% |  |
| `expenseApproverRole` | string | 15% | agency_admin |
| `hideFromWebsite` | bool | 7% |  |
| `isSandbox` | bool | 5% |  |
| `name` | string | 100% |  |
| `payrollSettings` | object | 22% |  |
| `payrollSettings.requireSeparateApproval` | bool | 22% |  |
| `publicLogoUrl` | string | 5% |  |
| `publicSlug` | string | 95% |  |
| `rera` | object | 93% |  |
| `rera.documentUrl` | string | 93% |  |
| `rera.expiryDate` | date | 78% | 2026-02-13 .. 2028-08-03 |
| `rera.issuanceDate` | date | 78% | 2004-02-14 .. 2025-12-26 |
| `rera.number` | string | 83% |  |
| `sandboxOf` | objectId | 5% |  |
| `status` | string | 100% | active |
| `tradeLicense` | object | 100% |  |
| `tradeLicense.authority` | string | 76% |  |
| `tradeLicense.companyName` | string | 88% |  |
| `tradeLicense.expiryDate` | date | 78% | 2026-07-04 .. 2027-09-09 |
| `tradeLicense.fileUrl` | string | 93% |  |
| `tradeLicense.issuanceDate` | date | 78% | 2005-03-26 .. 2025-12-26 |
| `tradeLicense.issuedFromEmirate` | string | 88% | Dubai |
| `tradeLicense.number` | string | 88% |  |
| `trialEndsAt` | null | 0% |  |
| `trialPlanKeys` | array | 2% |  |
| `trialPlanKeys[]` | string | 2% |  |
| `updatedAt` | date | 100% | 2026-10-24 .. 2026-12-08 |
| `vat` | object | 15% |  |
| `vat.documentUrl` | string | 10% |  |
| `vat.registrationNumber` | string | 12% |  |
| `vat.startDate` | date | 2% | 2027-06-12 .. 2027-06-12 |
| `vat.type` | string | 7% | abc, VAT Certificate |
| `workingDays` | array | 22% |  |
| `workingDays[]` | string | 22% |  |
| `workingHoursEnd` | string | 22% |  |
| `workingHoursStart` | string | 22% |  |
| `workspaceLabel` | string | 2% |  |

### users

204 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `address` | string | 10% |  |
| `bankDetails` | object | 2% |  |
| `bankDetails.accountName` | string | 2% |  |
| `bankDetails.accountNumber` | string | 2% |  |
| `bankDetails.bankName` | string | 2% |  |
| `bankDetails.branch` | string | 2% |  |
| `bankDetails.iban` | string | 2% |  |
| `bankDetails.swift` | string | 2% |  |
| `blockedUsers` | array | 0% |  |
| `brokerType` | string | 0% | Both |
| `compensationHistory` | array | 2% |  |
| `compensationHistory[]` | object | 2% |  |
| `compensationHistory[]._id` | objectId | 2% |  |
| `compensationHistory[].basicMinor` | int | 2% |  |
| `compensationHistory[].createdAt` | date | 2% | 2026-08-15 .. 2026-08-22 |
| `compensationHistory[].createdBy` | objectId | 2% |  |
| `compensationHistory[].currency` | string | 2% | AED |
| `compensationHistory[].currencyPrecision` | int | 2% |  |
| `compensationHistory[].effectiveFrom` | date | 2% | 2026-08-12 .. 2026-08-26 |
| `compensationHistory[].housingMinor` | int | 2% |  |
| `compensationHistory[].otherMinor` | int | 2% |  |
| `compensationHistory[].transportMinor` | int | 2% |  |
| `createdAt` | date | 100% | 2025-03-19 .. 2026-12-08 |
| `createdBy` | objectId | 36% |  |
| `dateOfBirth` | date/null | 12% | 1976-02-29 .. 2026-08-19 |
| `dateOfJoining` | date | 7% | 2025-08-25 .. 2026-09-25 |
| `deletedAt` | date | 28% | 2025-08-21 .. 2026-09-21 |
| `department` | string | 3% |  |
| `designation` | string | 3% |  |
| `documents` | object | 59% |  |
| `documents.additional` | array | 0% |  |
| `documents.brokerCard` | string | 14% |  |
| `documents.emiratesId` | string | 15% |  |
| `documents.passportCopy` | null | 0% |  |
| `documents.visaCopy` | string | 2% |  |
| `email` | string | 100% |  |
| `emergencyContact` | object | 1% |  |
| `emergencyContact.email` | string | 1% |  |
| `emergencyContact.name` | string | 1% |  |
| `emergencyContact.phone` | string | 1% |  |
| `emergencyContact.relationship` | string | 1% |  |
| `emiratesId` | object | 15% |  |
| `emiratesId.expiryDate` | date | 15% | 2026-01-12 .. 2035-04-23 |
| `emiratesId.issueDate` | date | 15% | 2023-05-10 .. 2026-08-25 |
| `emiratesId.number` | string | 15% |  |
| `employeeId` | string | 23% |  |
| `employmentStatus` | string | 22% | probation, permanent |
| `googleId` | string | 26% |  |
| `hierarchyNodeId` | null/objectId | 9% |  |
| `intent` | string | 20% |  |
| `interests` | array | 0% |  |
| `isIntegrationUser` | bool | 3% |  |
| `isSandboxUser` | bool | 1% |  |
| `isVerified` | bool | 100% |  |
| `isVerifiedOwner` | bool | 71% |  |
| `kyc` | object | 94% |  |
| `kyc.identityType` | string | 0% | eid |
| `kyc.media` | array | 0% |  |
| `kyc.media[]` | string | 0% |  |
| `kyc.passportInfo` | null | 0% |  |
| `kyc.reason` | string | 94% |  |
| `kyc.status` | string | 94% | unverified, verified, pending |
| `kyc.type` | string | 94% | non-resident, resident |
| `kyc.uaePassInfo` | null | 0% |  |
| `kyc.verificationDocumentUrl` | string | 0% |  |
| `kyc.verifiedEID` | string | 0% |  |
| `kyc.verifiedIdentityName` | string | 0% |  |
| `kyc.verifiedPhone` | string | 0% |  |
| `languages` | array | 22% |  |
| `languages[]` | string | 22% |  |
| `licenseKey` | string | 100% |  |
| `licenseNumber` | string | 17% |  |
| `managerId` | null/objectId | 19% |  |
| `name` | string | 100% |  |
| `nationality` | string | 23% |  |
| `officeLocation` | string | 2% |  |
| `organization` | object/string/null | 29% |  |
| `organization.id` | string | 19% |  |
| `organization.name` | string | 19% |  |
| `organizationId` | null/objectId | 50% |  |
| `otpAttempts` | int | 59% |  |
| `passport` | object | 2% |  |
| `passport.expiryDate` | null | 0% |  |
| `passport.issueDate` | null | 0% |  |
| `passport.number` | null | 0% |  |
| `password` | string | 52% |  |
| `payrollEndDate` | date | 1% | 2026-08-31 .. 2026-10-02 |
| `phone` | string | 38% |  |
| `preferences` | object | 96% |  |
| `preferences.areaUnit` | string | 63% | sqft, sqmt |
| `preferences.currency` | string | 63% | AED, INR |
| `preferences.emailNotifications` | object | 59% |  |
| `preferences.emailNotifications.leads` | bool | 59% |  |
| `preferences.emailNotifications.offers` | bool | 59% |  |
| `preferences.emailNotifications.projects` | bool | 59% |  |
| `preferences.language` | string | 96% |  |
| `preferences.notifications` | bool | 83% |  |
| `preferences.onboardingTourCompletedAt` | date | 9% | 2026-09-28 .. 2026-12-08 |
| `profileId` | objectId | 63% |  |
| `profilePicture` | string | 46% |  |
| `publicProfile` | object | 44% |  |
| `publicProfile.bio` | object | 0% |  |
| `publicProfile.bio.en` | string | 0% |  |
| `publicProfile.experienceSince` | int | 0% |  |
| `publicProfile.hiddenByAdmin` | object | 1% |  |
| `publicProfile.hiddenByAdmin.at` | date | 1% | 2026-10-07 .. 2026-10-07 |
| `publicProfile.hiddenByAdmin.by` | objectId | 1% |  |
| `publicProfile.hiddenByAdmin.reason` | string | 0% |  |
| `publicProfile.hiddenByAdmin.scope` | string | 1% |  |
| `publicProfile.responsivenessPublic` | bool | 14% |  |
| `publicProfile.showEmail` | bool | 14% |  |
| `publicProfile.showPhone` | bool | 14% |  |
| `publicProfile.showWhatsApp` | bool | 14% |  |
| `publicProfile.slug` | string | 40% |  |
| `publicProfile.slugHistory` | array | 0% |  |
| `publicProfile.specialties` | array | 0% |  |
| `publicProfile.specialties[]` | string | 0% |  |
| `publicProfile.visible` | bool | 14% |  |
| `resetEmailLastSentAt` | date | 2% | 2026-09-25 .. 2026-09-28 |
| `resetEmailWindowStartedAt` | date | 2% | 2026-09-25 .. 2026-09-28 |
| `resetEmailsSentInWindow` | int | 2% |  |
| `resetToken` | string | 26% |  |
| `resetTokenExpiry` | date | 26% | 2025-08-18 .. 2026-08-24 |
| `resetTokens` | array | 4% |  |
| `resetTokens[]` | object | 4% |  |
| `resetTokens[].expiresAt` | date | 4% | 2026-08-25 .. 2026-11-23 |
| `resetTokens[].hash` | string | 4% |  |
| `resetTokens[].issuedAt` | date | 4% | 2026-08-24 .. 2026-11-22 |
| `roles` | array | 96% |  |
| `roles[]` | string | 96% |  |
| `salaryStructure` | object | 2% |  |
| `salaryStructure.basic` | int | 2% |  |
| `salaryStructure.currency` | string | 2% | AED |
| `salaryStructure.housing` | int | 2% |  |
| `salaryStructure.other` | int | 2% |  |
| `salaryStructure.transport` | int | 2% |  |
| `skills` | array | 0% |  |
| `skills[]` | string | 0% |  |
| `status` | string | 100% | active, inactive, pending |
| `updatedAt` | date | 100% | 2026-06-23 .. 2026-12-08 |
| `verificationCode` | string | 10% |  |
| `verificationToken` | string | 4% |  |
| `verificationTokenExpiry` | date | 10% | 2025-07-25 .. 2026-09-27 |
| `whatsapp` | string | 22% |  |
| `whatsappNotifications` | object | 15% |  |
| `whatsappNotifications.optIn` | bool | 15% |  |

### hierarchynodes

19 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-07-09 .. 2026-12-01 |
| `createdBy` | objectId | 100% |  |
| `label` | string | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `parentId` | null/objectId | 58% |  |
| `updatedAt` | date | 100% | 2026-07-09 .. 2026-12-01 |

### profiles

33 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-07-06 .. 2026-11-22 |
| `createdBy` | objectId | 33% |  |
| `description` | string | 73% |  |
| `fieldGrants` | array | 0% |  |
| `isSystem` | bool | 100% |  |
| `label` | string | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | null/objectId | 33% |  |
| `permissions` | array | 88% |  |
| `permissions[]` | object | 88% |  |
| `permissions[].key` | string | 88% |  |
| `permissions[].modifyAll` | bool | 88% |  |
| `permissions[].viewAll` | bool | 88% |  |
| `tabVisibility` | array | 27% |  |
| `tabVisibility[]` | object | 27% |  |
| `tabVisibility[].key` | string | 27% |  |
| `tabVisibility[].visible` | bool | 27% |  |
| `updatedAt` | date | 100% | 2026-07-10 .. 2026-12-07 |

### roles

14 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-06-19 .. 2026-06-19 |
| `description` | string | 100% |  |
| `fieldGrants` | array | 0% |  |
| `isSystem` | bool | 100% |  |
| `label` | string | 100% |  |
| `name` | string | 100% |  |
| `permissions` | array | 86% |  |
| `permissions[]` | object | 86% |  |
| `permissions[].key` | string | 86% |  |
| `permissions[].scope` | string | 86% |  |
| `updatedAt` | date | 100% | 2026-08-10 .. 2026-08-10 |

### licenses

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `allowedPermissionSets` | array | 0% |  |
| `allowedRoles` | array | 100% |  |
| `allowedRoles[]` | string | 100% |  |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-06-23 |
| `description` | string | 100% |  |
| `isSystem` | bool | 100% |  |
| `key` | string | 100% |  |
| `name` | string | 100% |  |
| `seatCounted` | bool | 100% |  |
| `updatedAt` | date | 100% | 2026-09-30 .. 2026-12-07 |

### contacts

86 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accountId` | objectId | 63% |  |
| `assignee` | objectId | 63% |  |
| `birthdate` | date/null | 1% | 2000-02-09 .. 2000-02-09 |
| `brokerType` | string | 1% | Both |
| `contactPreferences` | object | 1% |  |
| `contactPreferences.email` | object | 1% |  |
| `contactPreferences.email.capturedAt` | date | 1% | 2026-09-28 .. 2026-09-28 |
| `contactPreferences.email.evidence` | string | 1% |  |
| `contactPreferences.email.source` | string | 1% |  |
| `contactPreferences.email.status` | string | 1% |  |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-12-08 |
| `createdBy` | objectId | 99% |  |
| `customFields` | object | 0% |  |
| `dateOfBirth` | date | 21% | 1976-02-29 .. 2026-06-17 |
| `dedupeKeys` | array | 20% |  |
| `dedupeKeys[]` | string | 20% |  |
| `deletedAt` | date | 1% | 2026-12-08 .. 2026-12-08 |
| `department` | string | 1% |  |
| `description` | string | 7% |  |
| `doNotCall` | bool | 63% |  |
| `documents` | object | 24% |  |
| `documents.additional` | array | 0% |  |
| `documents.brokerCard` | string | 23% |  |
| `documents.eid` | string | 23% |  |
| `documents.passport` | string | 0% |  |
| `documents.visaCopy` | string | 4% |  |
| `email` | string | 80% |  |
| `emailOptOut` | bool | 63% |  |
| `emiratesId` | object | 23% |  |
| `emiratesId.expiryDate` | date | 23% | 2026-01-12 .. 2035-04-23 |
| `emiratesId.issueDate` | date | 23% | 2024-07-11 .. 2026-07-24 |
| `emiratesId.number` | string | 23% |  |
| `fax` | string | 0% |  |
| `faxOptOut` | bool | 63% |  |
| `firstName` | string | 100% |  |
| `isPersonAccountShadow` | bool | 63% |  |
| `languages` | array | 23% |  |
| `languages[]` | string | 23% |  |
| `lastModifiedBy` | objectId | 63% |  |
| `lastName` | string | 99% |  |
| `leadSource` | string | 1% | Make an Offer |
| `licenseNumber` | string | 23% |  |
| `mailingAddress` | object | 16% |  |
| `mailingAddress.city` | string | 0% |  |
| `mailingAddress.country` | string | 1% |  |
| `mailingAddress.postalCode` | string | 0% |  |
| `mailingAddress.state` | string | 0% |  |
| `mailingAddress.street` | string | 0% |  |
| `mobilePhone` | string | 2% |  |
| `nationality` | string | 23% |  |
| `organizationId` | objectId | 99% |  |
| `otherAddress` | object | 16% |  |
| `otherAddress.city` | string | 0% |  |
| `otherAddress.country` | string | 1% |  |
| `otherAddress.postalCode` | string | 0% |  |
| `otherAddress.state` | string | 0% |  |
| `otherAddress.street` | string | 0% |  |
| `ownerId` | objectId | 63% |  |
| `phone` | string | 26% |  |
| `profilePic` | string | 23% |  |
| `recordTypeId` | string | 63% | person-contact, business-contact |
| `reportsTo` | null | 0% |  |
| `salutation` | string | 1% |  |
| `sourceLead` | objectId | 13% |  |
| `status` | string | 36% | active, inactive |
| `title` | string | 6% |  |
| `type` | string | 13% | employee |
| `updatedAt` | date | 100% | 2026-06-25 .. 2026-12-08 |
| `userId` | objectId | 35% |  |
| `whatsapp` | string | 23% |  |

### accounts

63 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accountName` | string | 100% |  |
| `accountNumber` | string | 100% |  |
| `accountSource` | string | 41% |  |
| `active` | bool | 100% |  |
| `annualRevenue` | int | 13% |  |
| `assignee` | objectId | 100% |  |
| `billingAddress` | object | 49% |  |
| `billingAddress.city` | string | 2% | Bangalore |
| `billingAddress.country` | string | 3% |  |
| `billingAddress.postalCode` | string | 2% |  |
| `billingAddress.state` | string | 0% |  |
| `billingAddress.street` | string | 2% |  |
| `birthdate` | null/date | 2% | 2000-02-09 .. 2000-02-09 |
| `contactPreferences` | object | 2% |  |
| `contactPreferences.email` | object | 2% |  |
| `contactPreferences.email.capturedAt` | date | 2% | 2026-10-22 .. 2026-10-22 |
| `contactPreferences.email.capturedBy` | objectId | 2% |  |
| `contactPreferences.email.source` | string | 2% |  |
| `contactPreferences.email.status` | string | 2% |  |
| `createdAt` | date | 100% | 2026-09-15 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `customFields` | object | 5% |  |
| `customFields.qaSfpFee` | int | 2% |  |
| `customFields.qaSfpNumber` | string | 3% |  |
| `customFields.qaSfpRate` | double | 2% |  |
| `customFields.qaSfpTax` | int | 2% |  |
| `dedupeKeys` | array | 27% |  |
| `dedupeKeys[]` | string | 27% |  |
| `deletedAt` | date | 10% | 2026-09-15 .. 2026-12-08 |
| `description` | string | 32% |  |
| `doNotCall` | bool | 100% |  |
| `email` | string | 52% |  |
| `emailOptOut` | bool | 100% |  |
| `fax` | string | 0% |  |
| `firstName` | string | 54% |  |
| `homePhone` | string | 0% |  |
| `industry` | string | 11% |  |
| `isPersonAccount` | bool | 100% |  |
| `lastModifiedBy` | objectId | 100% |  |
| `lastName` | string | 54% |  |
| `mobilePhone` | string | 3% |  |
| `numberOfEmployees` | int | 13% |  |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `ownership` | null/string | 11% |  |
| `parentId` | null/objectId | 2% |  |
| `personContactId` | objectId | 49% |  |
| `phone` | string | 11% |  |
| `rating` | null/string | 38% |  |
| `recordTypeId` | string | 100% | business-account, person-account, sadsad |
| `salutation` | string | 2% |  |
| `shippingAddress` | object | 49% |  |
| `shippingAddress.city` | string | 2% | Bangalore |
| `shippingAddress.country` | string | 3% |  |
| `shippingAddress.postalCode` | string | 2% |  |
| `shippingAddress.state` | string | 0% |  |
| `shippingAddress.street` | string | 2% |  |
| `sicCode` | string | 0% |  |
| `sourceLead` | objectId | 18% |  |
| `subIndustry` | string | 3% |  |
| `tickerSymbol` | string | 0% |  |
| `type` | null/string | 36% | Prospect, None, Customer, Partner |
| `updatedAt` | date | 100% | 2026-09-15 .. 2026-12-08 |
| `website` | string | 0% |  |

### contact_user_map

32 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `action` | string | 100% | already_linked, linked, needs_review, created |
| `candidates` | array | 0% |  |
| `contactEmail` | string/null | 97% |  |
| `contactName` | string | 100% |  |
| `firstSeenAt` | date | 100% | 2026-08-10 .. 2026-08-10 |
| `organizationId` | objectId/null | 97% |  |
| `reason` | string | 100% |  |
| `runAt` | date | 100% | 2026-08-10 .. 2026-08-10 |
| `userId` | objectId/null | 94% |  |

### agencypublicprofiles

39 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `contentStatus` | string | 100% | none, published |
| `createdAt` | date | 100% | 2026-10-07 .. 2026-11-22 |
| `draft` | object | 5% |  |
| `draft.about` | object | 5% |  |
| `draft.about.ar` | string | 0% |  |
| `draft.about.en` | string | 5% |  |
| `draft.areasServed` | array | 0% |  |
| `draft.contact` | object | 5% |  |
| `draft.contact.address` | string | 3% |  |
| `draft.contact.hours` | string | 3% |  |
| `draft.contact.mapUrl` | string | 3% |  |
| `draft.contact.phone` | string | 3% |  |
| `draft.contact.whatsapp` | string | 3% |  |
| `draft.coverUrl` | string | 5% |  |
| `draft.displayName` | string | 5% |  |
| `draft.highlights` | array | 0% |  |
| `draft.logoUrl` | string | 5% |  |
| `draft.socials` | object | 3% |  |
| `draft.socials.facebook` | string | 3% |  |
| `draft.socials.instagram` | string | 3% |  |
| `draft.socials.linkedin` | string | 3% |  |
| `draft.socials.tiktok` | string | 3% |  |
| `draft.socials.website` | string | 3% |  |
| `draft.socials.x` | string | 3% |  |
| `draft.socials.youtube` | string | 3% |  |
| `draft.tagline` | string | 5% |  |
| `organizationId` | objectId | 100% |  |
| `published` | object | 5% |  |
| `published.about` | object | 5% |  |
| `published.about.ar` | string | 0% |  |
| `published.about.en` | string | 5% |  |
| `published.areasServed` | array | 0% |  |
| `published.contact` | object | 5% |  |
| `published.contact.address` | string | 3% |  |
| `published.contact.hours` | string | 3% |  |
| `published.contact.mapUrl` | string | 3% |  |
| `published.contact.phone` | string | 3% |  |
| `published.contact.whatsapp` | string | 3% |  |
| `published.coverUrl` | string | 5% |  |
| `published.displayName` | string | 5% |  |
| `published.highlights` | array | 0% |  |
| `published.logoUrl` | string | 5% |  |
| `published.socials` | object | 3% |  |
| `published.socials.facebook` | string | 3% |  |
| `published.socials.instagram` | string | 3% |  |
| `published.socials.linkedin` | string | 3% |  |
| `published.socials.tiktok` | string | 3% |  |
| `published.socials.website` | string | 3% |  |
| `published.socials.x` | string | 3% |  |
| `published.socials.youtube` | string | 3% |  |
| `published.tagline` | string | 5% |  |
| `publishedAt` | date | 5% | 2026-10-07 .. 2026-10-08 |
| `publishedBy` | objectId | 5% |  |
| `publishedVersion` | int | 100% |  |
| `slug` | string | 100% |  |
| `slugHistory` | array | 0% |  |
| `status` | string | 100% | active |
| `updatedAt` | date | 100% | 2026-10-07 .. 2026-11-22 |
| `updatedBy` | objectId | 5% |  |

### publicdirectoryentries

117 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `agency` | object | 67% |  |
| `agency.licensingEmirate` | string | 60% | Dubai |
| `agency.logoUrl` | string | 30% |  |
| `agency.name` | string | 67% |  |
| `agency.orn` | string | 43% |  |
| `agency.slug` | string | 67% |  |
| `agentCount` | int | 33% |  |
| `areaCounts` | object | 9% |  |
| `areaCounts.abu-dhabi-industrial-city` | int | 2% |  |
| `areaCounts.abu-dhabi-island` | int | 2% |  |
| `areaCounts.al-barsha-south-fourth` | int | 2% |  |
| `areaCounts.al-hebiah-first` | int | 1% |  |
| `areaCounts.al-hebiah-fourth` | int | 2% |  |
| `areaCounts.al-khairan-first` | int | 2% |  |
| `areaCounts.arabian-ranches-3` | int | 2% |  |
| `areaCounts.bluewaters-island` | int | 2% |  |
| `areaCounts.burj-khalifa` | int | 2% |  |
| `areaCounts.business-bay` | int | 2% |  |
| `areaCounts.jabal-ali-first` | int | 2% |  |
| `areaCounts.jumeira-second` | int | 2% |  |
| `areaCounts.jumeirah-park` | int | 2% |  |
| `areaCounts.marsa-dubai` | int | 2% |  |
| `areaCounts.palm-jumeirah` | int | 2% |  |
| `areaCounts.seih-al-ghubb` | int | 2% |  |
| `areaCounts.wadi-al-safa-2` | int | 1% |  |
| `areaKeys` | array | 9% |  |
| `areaKeys[]` | string | 9% |  |
| `areas` | array | 9% |  |
| `areas[]` | object | 9% |  |
| `areas[].emirate` | string | 9% | Dubai, Ras Al Khaimah, Abu Dhabi, Fujairah |
| `areas[].key` | string | 9% |  |
| `areas[].label` | string | 9% |  |
| `areas[].listingCount` | int | 9% |  |
| `badges` | array | 53% |  |
| `badges[]` | string | 53% |  |
| `brn` | string | 24% |  |
| `computedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `contact` | object | 54% |  |
| `contact.phone` | string | 50% |  |
| `contact.whatsapp` | string | 31% |  |
| `designation` | string | 4% |  |
| `emirates` | array | 94% |  |
| `emirates[]` | string | 94% |  |
| `firstListedAt` | date | 10% | 2026-07-23 .. 2026-12-08 |
| `imageUrl` | string | 35% |  |
| `indexable` | bool | 100% |  |
| `kind` | string | 100% | agent, agency |
| `languages` | array | 37% |  |
| `languages[]` | string | 37% |  |
| `lastListingAt` | date | 10% | 2026-07-23 .. 2026-12-08 |
| `licensingEmirate` | string | 29% | Dubai |
| `liveListingCount` | int | 100% |  |
| `name` | string | 100% |  |
| `nameNorm` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `orn` | string | 29% |  |
| `propertyTypes` | array | 9% |  |
| `propertyTypes[]` | string | 9% | Apartment, Villa, Penthouse, Townhouse |
| `rankScore` | double/int | 100% |  |
| `refId` | objectId | 100% |  |
| `services` | object | 100% |  |
| `services.commercial` | int | 100% |  |
| `services.offPlan` | int | 100% |  |
| `services.rent` | int | 100% |  |
| `services.sale` | int | 100% |  |
| `slug` | string | 100% |  |
| `specialties` | array | 1% |  |
| `specialties[]` | string | 1% |  |
| `tier` | string | 33% | auto, enhanced |

### brokerregistrations

4 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `agency` | object | 100% |  |
| `agency.agentCount` | string | 75% |  |
| `agency.emirate` | string | 100% | Dubai, Abu Dhabi |
| `agency.name` | string | 100% |  |
| `consentAccepted` | bool | 100% |  |
| `contact` | object | 100% |  |
| `contact.email` | string | 100% |  |
| `contact.fullName` | string | 100% |  |
| `contact.phone` | string | 100% |  |
| `createdAt` | date | 100% | 2026-08-18 .. 2026-12-06 |
| `heardAboutUs` | string | 75% |  |
| `kind` | string | 100% | quick_interest |
| `meta` | object | 100% |  |
| `meta.emailAlreadyRegistered` | bool | 100% |  |
| `meta.ip` | string | 100% |  |
| `meta.source` | string | 100% | broker_portal |
| `meta.userAgent` | string | 100% |  |
| `referenceCode` | string | 100% |  |
| `review` | object | 50% |  |
| `review.reviewedAt` | date | 50% | 2026-08-18 .. 2026-12-06 |
| `review.reviewedBy` | objectId | 50% |  |
| `status` | string | 100% | under_review, submitted |
| `timeline` | array | 100% |  |
| `timeline[]` | object | 100% |  |
| `timeline[].action` | string | 100% | submitted, flagged, under_review |
| `timeline[].at` | date | 100% | 2026-08-18 .. 2026-12-06 |
| `timeline[].bySystem` | bool | 100% |  |
| `timeline[].byUserId` | objectId | 50% |  |
| `timeline[].note` | string | 50% |  |
| `updatedAt` | date | 100% | 2026-08-18 .. 2026-12-06 |


## CRM - leads, activity, pipeline

### leads

473 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `additionalSources` | array | 0% |  |
| `anonId` | string | 1% |  |
| `assignee` | objectId | 16% |  |
| `associatedProperty` | objectId/string | 42% |  |
| `associatedPropertyType` | string | 42% | Property, Project, Rental |
| `bedrooms` | null/object | 7% |  |
| `bedrooms.max` | int | 7% |  |
| `bedrooms.min` | int | 7% |  |
| `budget` | string/int/null | 28% |  |
| `budgetMin` | int/null | 7% |  |
| `capturedAt` | date | 1% | 2026-09-28 .. 2026-10-07 |
| `clientType` | string/null | 6% | None, end_user, investor |
| `contact` | objectId | 4% |  |
| `contactPreferences` | object | 2% |  |
| `contactPreferences.dncr` | object | 2% |  |
| `contactPreferences.dncr.listed` | bool | 2% |  |
| `contactPreferences.email` | object | 2% |  |
| `contactPreferences.email.basis` | string | 2% |  |
| `contactPreferences.email.capturedAt` | date | 2% | 2026-09-28 .. 2026-11-21 |
| `contactPreferences.email.capturedBy` | objectId | 1% |  |
| `contactPreferences.email.evidence` | string | 1% |  |
| `contactPreferences.email.source` | string | 2% |  |
| `contactPreferences.email.status` | string | 2% |  |
| `conversionActorId` | objectId | 6% |  |
| `conversionIdempotencyKey` | string | 6% |  |
| `conversionIntentFingerprint` | string | 6% |  |
| `convertedAccount` | objectId | 6% |  |
| `convertedAt` | date | 2% | 2026-09-16 .. 2026-11-15 |
| `convertedContact` | objectId | 6% |  |
| `convertedDeal` | objectId | 7% |  |
| `convertedOpportunity` | objectId | 6% |  |
| `countryCode` | string | 4% |  |
| `countryOfResidence` | string/null | 8% |  |
| `createdAt` | date | 100% | 2025-03-25 .. 2026-12-08 |
| `customFields` | object | 1% |  |
| `customFields.agencyName` | string | 0% |  |
| `customFields.channel` | string | 1% | property-showcase |
| `customFields.ctaOrigin` | string | 0% |  |
| `customFields.intent` | string | 0% | buy |
| `customFields.leadRequestId` | string | 0% |  |
| `customFields.pageUrl` | string | 0% |  |
| `customFields.profileKind` | string | 0% | agency |
| `customFields.profileSlug` | string | 0% |  |
| `customFields.propertyId` | string | 1% |  |
| `customFields.propertyName` | string | 1% |  |
| `customFields.sourceChannel` | string | 1% | direct, crm-landing |
| `customFields.sourceUrl` | string | 0% |  |
| `customFields.teamSize` | string | 0% |  |
| `dedupeKeys` | array | 17% |  |
| `dedupeKeys[]` | string | 17% |  |
| `deletedAt` | date | 72% | 2025-04-19 .. 2026-04-05 |
| `email` | string/null | 98% |  |
| `expectedMoveInDate` | date/null/date_out_of_range | 20% | 2025-03-24 .. 2100-12-29 |
| `fullName` | string | 100% |  |
| `intentLevel` | string | 4% | medium, high |
| `interestedIn` | string | 63% |  |
| `lastName` | string/null | 25% |  |
| `leadCategory` | string | 0% | Prime Buyer |
| `leadSource` | string | 14% |  |
| `leadType` | string | 25% | in, org |
| `logs` | array | 100% |  |
| `logs[]` | object | 100% |  |
| `logs[]._id` | objectId | 100% |  |
| `logs[].action` | string | 100% |  |
| `logs[].description` | string | 100% |  |
| `logs[].timestamp` | date | 100% | 2025-03-25 .. 2026-12-08 |
| `logs[].user` | objectId | 6% |  |
| `message` | string | 31% |  |
| `mortgage` | array | 2% |  |
| `mortgage[]` | object | 2% |  |
| `mortgage[]._id` | objectId | 2% |  |
| `mortgage[].createdAt` | date | 2% | 2026-01-07 .. 2026-08-26 |
| `mortgage[].downPayment` | string | 2% |  |
| `mortgage[].interestRate` | string | 2% |  |
| `mortgage[].loanAmount` | string | 2% |  |
| `mortgage[].loanDuration` | string | 2% |  |
| `mortgage[].propertyPrice` | string | 2% |  |
| `nationality` | string/null | 7% |  |
| `organizationId` | objectId | 24% |  |
| `phoneNumber` | string/null | 65% |  |
| `preferredLocation` | string | 20% |  |
| `preferredLocations` | array | 1% |  |
| `preferredLocations[]` | object | 1% |  |
| `preferredLocations[].featureType` | string | 1% | poi, neighborhood |
| `preferredLocations[].fullAddress` | string | 1% |  |
| `preferredLocations[].lat` | double | 1% |  |
| `preferredLocations[].lng` | double | 1% |  |
| `preferredLocations[].mapboxId` | string | 1% |  |
| `preferredLocations[].name` | string | 1% |  |
| `preferredLocations[].radiusKm` | int | 1% |  |
| `propertyReadiness` | null/string | 5% | Ready, None, Off-plan |
| `propertyType` | string/null | 56% |  |
| `requirementId` | objectId | 2% |  |
| `residency` | string/null | 7% | resident, non-resident, None |
| `serviceType` | string | 22% | Buy, Rent, Sell |
| `status` | string | 100% | New, New Lead, Qualified, Converted, Meeting, Prospect, Closed Won, Disqualified |
| `updatedAt` | date | 100% | 2025-04-19 .. 2026-12-08 |
| `userId` | objectId/null | 39% |  |

### activities

221 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `assignee` | objectId | 92% |  |
| `body` | string | 97% |  |
| `comments` | array | 0% |  |
| `comments[]` | object | 0% |  |
| `comments[]._id` | objectId | 0% |  |
| `comments[].body` | string | 0% |  |
| `comments[].createdAt` | date | 0% | 2026-06-24 .. 2026-06-24 |
| `comments[].createdBy` | objectId | 0% |  |
| `comments[].createdByName` | string | 0% |  |
| `completedAt` | date | 35% | 2026-09-18 .. 2026-12-08 |
| `createdAt` | date | 100% | 2026-06-24 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `deletedAt` | date | 0% | 2026-06-25 .. 2026-06-25 |
| `dueDate` | date | 17% | 2026-06-24 .. 2026-12-10 |
| `entity` | string | 100% |  |
| `entityId` | objectId | 100% |  |
| `linkedTask` | objectId | 17% |  |
| `organizationId` | objectId | 100% |  |
| `outboundMessageId` | objectId | 9% |  |
| `overdueReminderSentAt` | date | 12% | 2026-06-24 .. 2026-11-24 |
| `overdueSentAt` | date | 10% | 2026-10-05 .. 2026-11-24 |
| `participants` | array | 0% |  |
| `participants[]` | objectId | 0% |  |
| `relatedRecords` | array | 0% |  |
| `reminderMinutes` | int | 3% |  |
| `reminderSentAt` | date | 10% | 2026-06-24 .. 2026-11-24 |
| `reminders` | array | 3% |  |
| `reminders[]` | object | 3% |  |
| `reminders[].claimedAt` | date | 3% | 2026-11-15 .. 2026-11-21 |
| `reminders[].offsetMinutes` | int | 3% |  |
| `reminders[].sentAt` | date | 3% | 2026-11-15 .. 2026-11-21 |
| `status` | string | 100% | open, completed, cancelled |
| `subject` | string | 93% |  |
| `type` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-06-24 .. 2026-12-08 |
| `whatId` | objectId | 65% |  |
| `whatType` | string | 65% | Lead, Contact, Opportunity, Unit |
| `whoId` | objectId | 65% |  |
| `whoType` | string | 65% | User |

### tasks

77 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `assignee` | objectId | 100% |  |
| `comments` | array | 0% |  |
| `completedAt` | date | 18% | 2026-07-13 .. 2026-10-02 |
| `createdAt` | date | 100% | 2026-07-12 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `deletedAt` | date | 3% | 2026-09-07 .. 2026-09-28 |
| `description` | string | 49% |  |
| `dueDate` | date | 65% | 2026-07-14 .. 2026-12-10 |
| `endTime` | date | 23% | 2026-07-13 .. 2026-11-30 |
| `entity` | string | 52% |  |
| `entityId` | objectId | 52% |  |
| `kind` | string | 100% | task, meeting |
| `linkedActivity` | objectId | 49% |  |
| `location` | string | 5% |  |
| `organizationId` | objectId | 100% |  |
| `overdueReminderSentAt` | date | 35% | 2026-07-13 .. 2026-11-30 |
| `priority` | string | 60% |  |
| `relatedUnit` | objectId | 1% |  |
| `reminderMinutes` | int | 8% |  |
| `reminderSentAt` | date | 35% | 2026-07-13 .. 2026-11-30 |
| `startTime` | date | 25% | 2026-07-13 .. 2026-11-30 |
| `status` | string | 100% | open, completed, cancelled |
| `subject` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-07-13 .. 2026-12-08 |
| `watchers` | array | 8% |  |
| `watchers[]` | objectId | 8% |  |
| `workflowStepKey` | string | 32% |  |

### appointments

44 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attendees` | array | 100% |  |
| `attendees[]` | object | 100% |  |
| `attendees[].kind` | string | 100% | user, lead, contact |
| `attendees[].name` | string | 55% |  |
| `attendees[].refId` | objectId | 100% |  |
| `attendees[].response` | string | 100% |  |
| `createdAt` | date | 100% | 2026-09-28 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `deletedAt` | date | 4% | 2026-09-28 .. 2026-09-28 |
| `description` | string | 9% |  |
| `endTime` | date | 100% | 2026-07-13 .. 2027-01-09 |
| `external` | array | 0% |  |
| `history` | array | 59% |  |
| `history[]` | object | 59% |  |
| `history[].at` | date | 59% | 2026-09-28 .. 2026-12-08 |
| `history[].by` | objectId | 59% |  |
| `history[].from` | string | 4% |  |
| `history[].startTime` | date | 2% | 2026-10-01 .. 2026-10-01 |
| `history[].to` | string | 59% |  |
| `legacyTaskId` | objectId | 43% |  |
| `location` | object | 18% |  |
| `location.text` | string | 18% |  |
| `notices` | array | 55% |  |
| `notices[]` | object | 55% |  |
| `notices[].at` | date | 55% | 2026-10-05 .. 2026-12-08 |
| `notices[].channel` | string | 55% | in_app, email, none |
| `notices[].detail` | string | 48% |  |
| `notices[].key` | string | 55% |  |
| `notices[].outboundMessageId` | objectId | 32% |  |
| `notices[].status` | string | 55% | sent, skipped, failed |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `relatedTo` | object | 59% |  |
| `relatedTo.entity` | string | 59% |  |
| `relatedTo.entityId` | objectId | 59% |  |
| `relatedUnit` | objectId | 55% |  |
| `reminderMinutes` | int | 55% |  |
| `reminderSentAt` | date | 30% | 2026-07-13 .. 2026-11-30 |
| `startTime` | date | 100% | 2026-07-13 .. 2027-01-09 |
| `status` | string | 100% | scheduled, completed, cancelled, confirmed |
| `timezone` | string | 100% |  |
| `title` | string | 100% |  |
| `type` | string | 100% | viewing, meeting, valuation |
| `updatedAt` | date | 100% | 2026-09-28 .. 2026-12-08 |
| `viewing` | object | 57% |  |
| `viewing.formBOnFile` | bool | 55% |  |
| `viewing.formBSource` | string | 14% | agent |
| `viewing.notifyClient` | bool | 2% |  |
| `viewing.units` | array | 55% |  |
| `viewing.units[]` | object | 55% |  |
| `viewing.units[].order` | int | 55% |  |
| `viewing.units[].unitId` | objectId | 55% |  |

### opportunities

138 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accountId` | objectId/null | 96% |  |
| `amount` | int/double | 95% |  |
| `assignee` | objectId | 100% |  |
| `closeDate` | date | 100% | 2000-02-01 .. 2027-03-20 |
| `competitors` | array | 0% |  |
| `convertedFromLead` | objectId | 20% |  |
| `createdAt` | date | 100% | 2026-09-16 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `customFields` | object | 0% |  |
| `deletedAt` | date | 3% | 2026-09-16 .. 2026-12-08 |
| `description` | string | 32% |  |
| `forecastCategory` | string | 100% | Closed, Pipeline, Best Case, Omitted, Commit |
| `isClosed` | bool | 100% |  |
| `isWon` | bool | 100% |  |
| `lastModifiedBy` | objectId | 67% |  |
| `leadPersonKey` | string | 18% |  |
| `leadSource` | string | 44% |  |
| `lossReason` | string | 5% |  |
| `name` | string | 100% |  |
| `nextStep` | string | 28% |  |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `participantContactIds` | array | 1% |  |
| `participantContactIds[]` | objectId | 1% |  |
| `primaryContactId` | objectId/null | 34% |  |
| `probability` | int | 100% |  |
| `property` | objectId | 21% |  |
| `propertyName` | string | 12% |  |
| `recordTypeId` | string | 100% | re-sale, re-offplan, re-rental, default-opportunity |
| `skippedStageIds` | array | 11% |  |
| `skippedStageIds[]` | string | 11% |  |
| `sourceLeads` | array | 20% |  |
| `sourceLeads[]` | objectId | 20% |  |
| `stage` | string | 100% |  |
| `type` | string | 38% | New Business, Upsell, Existing Business – Upgrade, Renewal |
| `updatedAt` | date | 100% | 2026-09-16 .. 2026-12-08 |
| `wonAt` | date | 49% | 2026-01-05 .. 2026-11-21 |

### opportunityteammembers

339 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accessLevel` | string | 100% | read_write, read |
| `active` | bool | 100% |  |
| `addedBy` | objectId | 97% |  |
| `addedDate` | date | 100% | 2026-09-16 .. 2026-12-08 |
| `createdAt` | date | 100% | 2026-09-16 .. 2026-12-08 |
| `createdBy` | objectId | 93% |  |
| `opportunityId` | objectId | 100% |  |
| `order` | int | 100% |  |
| `organizationId` | objectId | 100% |  |
| `role` | string | 83% |  |
| `roleHierarchyNodeId` | objectId | 80% |  |
| `sharePct` | int | 96% |  |
| `splitType` | string | 13% | revenue |
| `teamRole` | string | 97% | Sales Rep, Owner |
| `updatedAt` | date | 100% | 2026-09-16 .. 2026-12-08 |
| `userId` | objectId | 100% |  |

### offers

69 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `assignee` | objectId | 64% |  |
| `buyer` | objectId | 62% |  |
| `buyerDetails` | object | 100% |  |
| `buyerDetails.email` | string | 68% |  |
| `buyerDetails.isVerified` | bool | 100% |  |
| `buyerDetails.name` | string | 12% |  |
| `buyerDetails.phone` | null/string | 6% |  |
| `buyerDetails.preApproved` | bool | 100% |  |
| `buyerDetails.status` | string | 100% | active |
| `coBrokeSplitPct` | int | 32% |  |
| `conversation` | array | 62% |  |
| `conversation[]` | object | 62% |  |
| `conversation[]._id` | objectId | 62% |  |
| `conversation[].attachments` | array | 0% |  |
| `conversation[].message` | string | 62% |  |
| `conversation[].offerAmount` | int | 4% |  |
| `conversation[].originalMessage` | string | 7% |  |
| `conversation[].readBy` | array | 14% |  |
| `conversation[].readBy[]` | object | 14% |  |
| `conversation[].readBy[]._id` | objectId | 14% |  |
| `conversation[].readBy[].at` | date | 14% | 2026-06-25 .. 2026-10-21 |
| `conversation[].readBy[].user` | objectId | 14% |  |
| `conversation[].sender` | objectId | 62% |  |
| `conversation[].status` | string | 62% | pending, filtering, countered |
| `conversation[].timestamp` | date | 62% | 2025-07-28 .. 2026-10-05 |
| `counterOfferAmount` | int | 4% |  |
| `createdAt` | date | 100% | 2025-07-28 .. 2026-11-13 |
| `createdBy` | objectId | 38% |  |
| `dealMatchId` | objectId | 32% |  |
| `externalAgencyName` | string | 32% |  |
| `externalAgentId` | objectId | 32% |  |
| `externalAgentName` | string | 32% |  |
| `externalOrganizationId` | objectId | 32% |  |
| `image` | array | 38% |  |
| `image[]` | string | 38% |  |
| `isExternal` | bool | 46% |  |
| `isPrimaryOpportunity` | bool | 46% |  |
| `listAmount` | int/double | 100% |  |
| `market` | string | 32% | secondary |
| `offerAmount` | int | 100% |  |
| `offerId` | string | 68% |  |
| `organizationId` | objectId | 67% |  |
| `property` | objectId | 100% |  |
| `propertyName` | string | 100% |  |
| `requirementId` | objectId | 32% |  |
| `seller` | objectId | 62% |  |
| `sellerDetails` | object | 100% |  |
| `sellerDetails.email` | string | 62% |  |
| `sellerDetails.isVerified` | bool | 100% |  |
| `sellerDetails.name` | string | 62% |  |
| `sellerDetails.phone` | string | 39% |  |
| `sellerDetails.status` | string | 100% | active, inactive, pending |
| `stage` | string | 38% | Qualification, Won |
| `status` | string | 100% | pending, countered |
| `updatedAt` | date | 100% | 2026-06-08 .. 2026-11-13 |
| `wonAt` | date | 9% | 2026-09-22 .. 2026-11-13 |

### requirements

18 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `alternateCriteria` | array | 0% |  |
| `attributeClasses` | object | 50% |  |
| `attributeClasses.bedrooms` | string | 50% |  |
| `attributeClasses.developer` | string | 50% |  |
| `attributeClasses.location` | string | 50% |  |
| `attributeClasses.price` | string | 50% |  |
| `attributeClasses.project` | string | 50% |  |
| `attributeClasses.propertyType` | string | 50% | must |
| `attributeClasses.size` | string | 50% |  |
| `budgetBandOnly` | bool | 100% |  |
| `budgetMax` | int | 89% |  |
| `budgetMin` | int | 67% |  |
| `createdAt` | date | 100% | 2026-09-20 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `criteria` | object | 100% |  |
| `criteria.bedrooms` | object | 61% |  |
| `criteria.bedrooms.max` | int | 28% |  |
| `criteria.bedrooms.min` | int | 61% |  |
| `criteria.city` | string | 67% | Dubai, Sharjah |
| `criteria.community` | string | 72% |  |
| `criteria.communityNormalized` | string | 61% |  |
| `criteria.currency` | string | 100% | AED |
| `criteria.developerId` | null | 0% |  |
| `criteria.emirate` | string | 11% | Sharjah |
| `criteria.intent` | string | 100% | sale, rent |
| `criteria.locationIds` | array | 0% |  |
| `criteria.locationNames` | array | 11% |  |
| `criteria.locationNames[]` | string | 11% |  |
| `criteria.market` | string | 100% | secondary, any, primary |
| `criteria.positionTags` | array | 0% |  |
| `criteria.price` | object | 89% |  |
| `criteria.price.max` | int | 89% |  |
| `criteria.price.min` | int | 67% |  |
| `criteria.projectId` | null | 0% |  |
| `criteria.propertyTypes` | array | 89% |  |
| `criteria.propertyTypes[]` | string | 89% | Apartment, Villa, Retail |
| `criteria.readiness` | string | 6% | offplan |
| `dismissedListingIds` | array | 0% |  |
| `intent` | string | 100% | buy, rent |
| `lastMatchScanned` | int | 94% |  |
| `lastMatchTruncated` | bool | 94% |  |
| `lastMatchedAt` | date | 94% | 2026-09-22 .. 2026-12-08 |
| `leadId` | objectId | 50% |  |
| `market` | string | 100% | secondary, any, primary |
| `nearMisses` | array | 33% |  |
| `nearMissesAt` | date | 94% | 2026-09-22 .. 2026-12-08 |
| `nearMisses[]` | object | 33% |  |
| `nearMisses[].failedOn` | array | 33% |  |
| `nearMisses[].failedOn[]` | string | 33% |  |
| `nearMisses[].listingId` | objectId | 33% |  |
| `nearMisses[].score` | double/int | 33% |  |
| `nearMisses[].scoreBreakdown` | array | 33% |  |
| `nearMisses[].scoreBreakdown[]` | object | 33% |  |
| `nearMisses[].scoreBreakdown[].attribute` | string | 33% |  |
| `nearMisses[].scoreBreakdown[].class` | string | 33% |  |
| `nearMisses[].scoreBreakdown[].confidence` | string | 33% |  |
| `nearMisses[].scoreBreakdown[].contribution` | int | 33% |  |
| `nearMisses[].scoreBreakdown[].detail` | string | 33% |  |
| `nearMisses[].scoreBreakdown[].label` | string | 33% |  |
| `nearMisses[].scoreBreakdown[].matched` | int | 33% |  |
| `nearMisses[].scoreBreakdown[].weight` | int | 33% |  |
| `notes` | string | 11% |  |
| `notifiedOfMatchAt` | date | 17% | 2026-09-25 .. 2026-12-03 |
| `notifyOnNewMatch` | bool | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownerUserId` | objectId | 100% |  |
| `publishedAt` | date | 28% | 2026-09-23 .. 2026-09-23 |
| `publishedToExchange` | bool | 100% |  |
| `status` | string | 100% | open |
| `title` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-09-22 .. 2026-12-08 |

### leadassignmentrules

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `conditionTree` | object | 67% |  |
| `conditionTree.children` | array | 33% |  |
| `conditionTree.children[]` | object | 33% |  |
| `conditionTree.children[].field` | string | 33% |  |
| `conditionTree.children[].operator` | string | 33% |  |
| `conditionTree.children[].value` | string/int | 33% |  |
| `conditionTree.field` | string | 33% |  |
| `conditionTree.junctions` | array | 33% |  |
| `conditionTree.junctions[]` | string | 33% |  |
| `conditionTree.operator` | string | 33% |  |
| `conditionTree.value` | string | 33% |  |
| `conditionVersion` | int | 67% |  |
| `conditions` | array | 33% |  |
| `conditions[]` | object | 33% |  |
| `conditions[].field` | string | 33% |  |
| `conditions[].operator` | string | 33% |  |
| `conditions[].sortOrder` | int | 33% |  |
| `conditions[].value` | string | 33% |  |
| `createdAt` | date | 100% | 2026-11-15 .. 2026-11-15 |
| `createdBy` | objectId | 100% |  |
| `cursor` | int | 100% |  |
| `fallbackUserId` | objectId | 67% |  |
| `members` | array | 100% |  |
| `members[]` | object | 100% |  |
| `members[].active` | bool | 100% |  |
| `members[].lastAssignedAt` | date | 100% | 2026-11-15 .. 2026-12-08 |
| `members[].userId` | objectId | 100% |  |
| `members[].weight` | int | 100% |  |
| `name` | string | 100% |  |
| `objectType` | string | 100% | Lead |
| `order` | int | 100% |  |
| `organizationId` | objectId | 100% |  |
| `poolUserIds` | array | 0% |  |
| `reevaluate` | object | 33% |  |
| `reevaluate.enabled` | bool | 33% |  |
| `reevaluate.fields` | array | 33% |  |
| `reevaluate.fields[]` | string | 33% |  |
| `strategy` | string | 100% | sequential |
| `updatedAt` | date | 100% | 2026-11-15 .. 2026-12-08 |

### assignmentlogs

12 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `assignedUserId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-11-15 .. 2026-12-08 |
| `fallbackUsed` | bool | 100% |  |
| `objectType` | string | 100% | Lead |
| `organizationId` | objectId | 100% |  |
| `recordId` | objectId | 100% |  |
| `ruleId` | objectId | 100% |  |
| `ruleName` | string | 100% |  |
| `strategyUsed` | string | 100% | sequential, fallback |

### dealmatches

41 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `agreementId` | objectId | 27% |  |
| `awaitingOrganizationId` | objectId | 15% |  |
| `counterRounds` | int | 100% |  |
| `createdAt` | date | 100% | 2026-09-22 .. 2026-12-08 |
| `demandAgentId` | objectId | 100% |  |
| `demandOpportunityId` | objectId | 27% |  |
| `demandOrganizationId` | objectId | 100% |  |
| `expiresAt` | date | 73% | 2026-10-04 .. 2027-01-07 |
| `initiatedBy` | string | 100% |  |
| `listingAgentId` | objectId | 100% |  |
| `listingId` | objectId | 100% |  |
| `listingOrganizationId` | objectId | 100% |  |
| `matchedCriteriaGroup` | int | 100% |  |
| `proposedSplitPct` | int | 44% |  |
| `requestedAt` | date | 44% | 2026-09-22 .. 2026-11-13 |
| `requirementId` | objectId | 100% |  |
| `respondedAt` | date | 27% | 2026-09-22 .. 2026-11-13 |
| `score` | int/double | 100% |  |
| `scoreBreakdown` | array | 100% |  |
| `scoreBreakdown[]` | object | 100% |  |
| `scoreBreakdown[].attribute` | string | 100% |  |
| `scoreBreakdown[].class` | string | 100% |  |
| `scoreBreakdown[].confidence` | string | 100% |  |
| `scoreBreakdown[].contribution` | int/double | 100% |  |
| `scoreBreakdown[].detail` | string | 100% |  |
| `scoreBreakdown[].label` | string | 100% |  |
| `scoreBreakdown[].matched` | int/double | 100% |  |
| `scoreBreakdown[].weight` | int | 100% |  |
| `scoredWithConfigVersion` | string | 100% |  |
| `status` | string | 100% | withdrawn, expired, suggested, in_progress, won |
| `supplyOpportunityId` | objectId | 27% |  |
| `timeline` | array | 100% |  |
| `timeline[]` | object | 100% |  |
| `timeline[].action` | string | 100% |  |
| `timeline[].actorOrgId` | objectId | 44% |  |
| `timeline[].actorUserId` | objectId | 44% |  |
| `timeline[].at` | date | 100% | 2026-09-22 .. 2026-12-08 |
| `timeline[].note` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-09-22 .. 2026-12-08 |
| `withdrawReason` | string | 2% |  |

### cobrokeagreements

11 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `acceptedByA` | object | 100% |  |
| `acceptedByA.at` | date | 100% | 2026-09-22 .. 2026-11-13 |
| `acceptedByA.ip` | string | 91% |  |
| `acceptedByA.userId` | objectId | 100% |  |
| `acceptedByB` | object | 100% |  |
| `acceptedByB.at` | date | 100% | 2026-09-22 .. 2026-11-13 |
| `acceptedByB.ip` | string | 9% |  |
| `acceptedByB.userId` | objectId | 100% |  |
| `agreedAt` | date | 100% | 2026-09-22 .. 2026-11-13 |
| `agreedSplitPct` | int | 100% |  |
| `commissionBasis` | string | 100% |  |
| `createdAt` | date | 100% | 2026-09-22 .. 2026-11-13 |
| `dealMatchId` | objectId | 100% |  |
| `documentId` | objectId | 9% |  |
| `partyA` | object | 100% |  |
| `partyA.agentId` | objectId | 100% |  |
| `partyA.agentName` | string | 100% |  |
| `partyA.orgName` | string | 100% |  |
| `partyA.organizationId` | objectId | 100% |  |
| `partyA.role` | string | 100% | listing |
| `partyB` | object | 100% |  |
| `partyB.agentId` | objectId | 100% |  |
| `partyB.agentName` | string | 100% |  |
| `partyB.orgName` | string | 100% |  |
| `partyB.organizationId` | objectId | 100% |  |
| `partyB.role` | string | 100% | buyer |
| `updatedAt` | date | 100% | 2026-09-22 .. 2026-11-13 |
| `version` | int | 100% |  |

### exchangelistings

37 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `anonymised` | bool | 100% |  |
| `askingPrice` | int | 81% |  |
| `commissionPayer` | string | 100% |  |
| `commissionPct` | int/double | 5% |  |
| `coverImageSourceUrl` | string | 3% |  |
| `coverImageUrl` | string | 3% |  |
| `createdAt` | date | 100% | 2026-09-22 .. 2026-12-03 |
| `criteria` | object | 100% |  |
| `criteria.bathrooms` | object | 73% |  |
| `criteria.bathrooms.max` | int | 73% |  |
| `criteria.bathrooms.min` | int | 73% |  |
| `criteria.bedrooms` | object | 92% |  |
| `criteria.bedrooms.max` | int | 92% |  |
| `criteria.bedrooms.min` | int | 92% |  |
| `criteria.city` | string | 100% | Dubai, Sharjah, Abu Dhabi, Fujairah, Ajman |
| `criteria.community` | string | 95% |  |
| `criteria.communityNormalized` | string | 95% |  |
| `criteria.currency` | string | 100% | AED |
| `criteria.developerId` | null | 0% |  |
| `criteria.developerName` | string | 8% |  |
| `criteria.emirate` | string | 97% | Dubai, Sharjah, Abu Dhabi, Fujairah, Ajman |
| `criteria.floor` | object | 24% |  |
| `criteria.floor.max` | int | 24% |  |
| `criteria.floor.min` | int | 24% |  |
| `criteria.furnishing` | string | 43% | Unfurnished, Furnished, Partially Furnished |
| `criteria.intent` | string | 100% | sale, rent |
| `criteria.locationIds` | array | 0% |  |
| `criteria.locationNames` | array | 100% |  |
| `criteria.locationNames[]` | string | 100% |  |
| `criteria.market` | string | 100% | secondary |
| `criteria.positionTags` | array | 5% |  |
| `criteria.positionTags[]` | string | 5% |  |
| `criteria.price` | object | 100% |  |
| `criteria.price.max` | int | 100% |  |
| `criteria.price.min` | int | 100% |  |
| `criteria.projectId` | null | 0% |  |
| `criteria.projectName` | string | 11% |  |
| `criteria.propertyTypes` | array | 100% |  |
| `criteria.propertyTypes[]` | string | 100% | Apartment, Villa, Retail, Townhouse, Penthouse |
| `criteria.sizeSqft` | object | 70% |  |
| `criteria.sizeSqft.max` | int/double | 70% |  |
| `criteria.sizeSqft.min` | int/double | 70% |  |
| `criteria.view` | string | 38% |  |
| `exclusivity` | string | 100% |  |
| `expiresAt` | date | 5% | 2026-09-23 .. 2026-09-24 |
| `intent` | string | 100% | sale, rent |
| `market` | string | 100% | secondary |
| `offeredSplitPct` | int | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownerUserId` | objectId | 100% |  |
| `priceDisplay` | string | 16% |  |
| `propertyKey` | string | 40% |  |
| `publishedAt` | date | 100% | 2026-09-22 .. 2026-12-03 |
| `publishedBy` | objectId | 24% |  |
| `rentAnnual` | int | 19% |  |
| `stats` | object | 100% |  |
| `stats.openRequests` | int | 100% |  |
| `stats.suggestedMatches` | int | 100% |  |
| `stats.views` | int | 100% |  |
| `status` | string | 100% | open_for_deals, withdrawn, paused |
| `unitId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-09-22 .. 2026-12-08 |
| `visibility` | string | 100% |  |
| `withdrawnAt` | date | 11% | 2026-09-22 .. 2026-09-24 |


## CRM - deals, commission, targets

### salesorders

91 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `activeICMRunId` | objectId | 19% |  |
| `bathrooms` | int | 6% |  |
| `bedrooms` | int | 6% |  |
| `buyerInstallments` | array | 2% |  |
| `buyerInstallments[]` | object | 2% |  |
| `buyerInstallments[].amountMinor` | int | 2% |  |
| `buyerInstallments[].currency` | string | 2% | AED |
| `buyerInstallments[].dueAt` | date | 2% | 2026-11-10 .. 2026-11-10 |
| `buyerInstallments[].key` | string | 2% |  |
| `buyerInstallments[].paidAt` | date | 1% | 2026-11-12 .. 2026-11-13 |
| `buyerInstallments[].receiptRecordFileId` | objectId | 1% |  |
| `buyerInstallments[].status` | string | 2% | paid, unpaid |
| `cancelledAt` | date | 6% | 2026-10-01 .. 2026-11-25 |
| `coBrokeReceivedBy` | string | 3% |  |
| `commissionBasis` | string | 100% |  |
| `commissionBasisEvents` | array | 1% |  |
| `commissionBasisEvents[]` | object | 1% |  |
| `commissionBasisEvents[]._id` | objectId | 1% |  |
| `commissionBasisEvents[].amount` | int | 1% |  |
| `commissionBasisEvents[].kind` | string | 1% | deduction |
| `commissionBasisEvents[].occurredAt` | date | 1% | 2026-10-01 .. 2026-10-01 |
| `commissionBasisEvents[].recordedAt` | date | 1% | 2026-10-01 .. 2026-10-01 |
| `commissionBasisEvents[].recordedBy` | objectId | 1% |  |
| `commissionBasisEvents[].reference` | string | 1% |  |
| `commissionEligible` | bool | 92% |  |
| `commissionEligibleAt` | date | 69% | 2026-01-05 .. 2026-11-15 |
| `commissionEligibleBy` | objectId | 69% |  |
| `commissionPayer` | string | 100% |  |
| `commissionPct` | int/double | 100% |  |
| `commissionSchedule` | array | 0% |  |
| `commissionVatAmount` | int/double | 45% |  |
| `commissionVatRatePct` | int | 45% |  |
| `createdAt` | date | 100% | 2026-09-22 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `currency` | string | 100% | AED, 989 |
| `customDeveloperName` | string | 1% |  |
| `customFields` | object | 8% |  |
| `customFields.qaSfpSoCalc` | int | 8% |  |
| `customProjectName` | string | 20% |  |
| `customerAccountId` | objectId | 87% |  |
| `customerContactId` | objectId | 1% |  |
| `customerName` | string | 92% |  |
| `dealMatchId` | objectId | 11% |  |
| `description` | string | 50% |  |
| `developerId` | objectId | 35% |  |
| `disputeHold` | bool | 92% |  |
| `eligibilityApprovalRequestId` | objectId | 21% |  |
| `eligibilityApprovalStatus` | string | 96% | approved, not_requested, not_required, pending |
| `eligibilityDecidedAt` | date | 16% | 2026-10-25 .. 2026-11-15 |
| `eligibilityDecidedBy` | objectId | 16% |  |
| `emirate` | string | 91% | Dubai, Sharjah, Abu Dhabi, Fujairah |
| `isExternal` | bool | 100% |  |
| `lastModifiedBy` | objectId | 42% |  |
| `leaseEndDate` | date | 22% | 2026-11-30 .. 2027-11-30 |
| `leaseStartDate` | date | 22% | 2026-01-25 .. 2026-12-01 |
| `legalHold` | bool | 92% |  |
| `listedByAgencyId` | objectId | 92% |  |
| `listingAgentId` | objectId | 3% |  |
| `market` | string | 96% | primary, secondary, rental |
| `name` | string | 92% |  |
| `numberOfCheques` | int | 19% |  |
| `opportunityId` | objectId | 100% |  |
| `opportunityLinked` | bool | 92% |  |
| `opportunitySource` | string | 96% | crm, dealmatcher |
| `orderNumber` | string | 92% |  |
| `organizationId` | objectId | 100% |  |
| `otherCharges` | array | 0% |  |
| `ownershipPending` | bool | 92% |  |
| `price` | int/double | 100% |  |
| `priceCadence` | string | 21% |  |
| `projectId` | objectId | 18% |  |
| `projectUnitId` | objectId | 4% |  |
| `recordTypeId` | string | 92% | primary, secondary, rental |
| `regulatoryReferences` | object | 3% |  |
| `regulatoryReferences.dldReference` | string | 0% |  |
| `regulatoryReferences.offPlanRegistrationNumber` | string | 0% |  |
| `regulatoryReferences.reraPermitNumber` | string | 0% |  |
| `regulatoryReferences.titleDeedNumber` | string | 0% |  |
| `regulatoryReferences.vatRegistrationNumber` | string | 0% |  |
| `retainedUntil` | date | 20% | 2033-01-15 .. 2033-11-15 |
| `salesOrderDate` | date | 92% | 2026-01-05 .. 2026-12-08 |
| `sellerAccountId` | objectId | 1% |  |
| `sellerName` | string | 1% |  |
| `sellingAgentId` | objectId | 75% |  |
| `sellingAgentRoleId` | objectId | 64% |  |
| `sourceCommissionAmount` | int/double | 96% |  |
| `sourceCommissionFlatAmount` | int | 1% |  |
| `sourceCommissionRatePct` | int/double | 94% |  |
| `sourceCommissionRateSource` | string | 96% | primary_agreed_percent, secondary_agreed_percent, rental_agreed_percent, rental_agreed_flat |
| `status` | string | 100% | approved, draft, cancelled, commission_eligible, confirmed |
| `totalPrice` | int/double | 100% |  |
| `transferFee` | object | 100% |  |
| `transferFee.amount` | int/double | 100% |  |
| `transferFee.authority` | string | 100% |  |
| `transferFee.label` | string | 50% |  |
| `transferFee.ratePct` | int | 100% |  |
| `unitDetails` | object | 6% |  |
| `unitDetails.areaUnit` | string | 6% | sq_ft |
| `unitDetails.availabilityCount` | int | 6% |  |
| `unitDetails.bathrooms` | int | 6% |  |
| `unitDetails.bedrooms` | string | 6% |  |
| `unitDetails.design` | string | 0% |  |
| `unitDetails.features` | array | 0% |  |
| `unitDetails.floorPlan` | object | 4% |  |
| `unitDetails.floorPlan.fullImage` | string | 4% |  |
| `unitDetails.size` | int/double | 6% |  |
| `unitDetails.startingPrice` | int | 6% |  |
| `unitDetails.subType` | string | 6% | Apartment |
| `unitDetails.unitNo` | string | 0% |  |
| `unitDetails.unitType` | string | 6% | STUDIO TYPE A, 1BR TYPE A, STUDIO TYPE D, 2BR TYPE A |
| `unitId` | objectId | 46% |  |
| `updatedAt` | date | 100% | 2026-10-01 .. 2026-12-08 |

### commissions

4 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `agencyShare` | int | 100% |  |
| `createdAt` | date | 100% | 2026-09-22 .. 2026-10-01 |
| `dealId` | objectId | 100% |  |
| `grossCommission` | int | 100% |  |
| `instalments` | array | 0% |  |
| `organizationId` | objectId | 100% |  |
| `period` | string | 100% | 2026-09, 2026-10 |
| `rate` | int | 100% |  |
| `roundingAdjustment` | int | 100% |  |
| `saleAmount` | int | 100% |  |
| `splits` | array | 0% |  |
| `teamSplits` | array | 0% |  |
| `updatedAt` | date | 100% | 2026-09-22 .. 2026-10-01 |

### icmtransactions

56 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `adjustmentForId` | objectId | 9% |  |
| `allocationTrace` | object | 91% |  |
| `allocationTrace.currency` | string | 91% | AED |
| `allocationTrace.incentiveTrace` | object | 9% |  |
| `allocationTrace.incentiveTrace.hierarchyNodeId` | string | 9% |  |
| `allocationTrace.incentiveTrace.lineKey` | string | 9% |  |
| `allocationTrace.incentiveTrace.ruleId` | string | 9% |  |
| `allocationTrace.incentiveTrace.sourceUserId` | string | 9% | 6ade222c77f9a1cbc23f6368, 6ade23098e0a5c4b3509bc02 |
| `allocationTrace.incentiveTrace.transactionKind` | string | 9% | manager_override |
| `allocationTrace.poolMinor` | int | 91% |  |
| `allocationTrace.residualMinor` | int | 91% |  |
| `allocationTrace.targetLineKey` | string | 91% |  |
| `amountMinor` | int | 100% |  |
| `approvalRequestId` | objectId | 62% |  |
| `approvedAt` | date | 66% | 2026-10-14 .. 2026-11-15 |
| `approvedBy` | objectId | 66% |  |
| `basisAmount` | int/double | 91% |  |
| `calculationField` | string | 91% |  |
| `calculationRunId` | objectId | 100% |  |
| `commissionNumber` | string | 93% |  |
| `createdAt` | date | 100% | 2026-10-13 .. 2026-12-02 |
| `currency` | string | 100% | AED |
| `customFields` | object | 0% |  |
| `deductionMinor` | int | 96% |  |
| `earnedAt` | date | 96% | 2026-01-15 .. 2026-12-02 |
| `fxSnapshot` | object | 100% |  |
| `fxSnapshot.effectiveAt` | date | 100% | 2026-01-15 .. 2026-11-15 |
| `fxSnapshot.fromCurrency` | string | 100% | AED |
| `fxSnapshot.rate` | string | 100% |  |
| `fxSnapshot.source` | string | 100% | identity |
| `fxSnapshot.toCurrency` | string | 100% | AED |
| `grossMinor` | int | 96% |  |
| `kind` | string | 100% | base, flat, manager_override, deduction, adjustment |
| `lineKey` | string | 100% |  |
| `milestoneRelease` | bool | 4% |  |
| `moneyScale` | string | 96% |  |
| `netMinor` | int | 96% |  |
| `organizationId` | objectId | 100% |  |
| `paidAt` | date | 4% | 2026-10-27 .. 2026-10-27 |
| `participantRole` | string | 91% | Selling Agent, Team Member, Manager, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 National Manager, CX26 Branch Manager |
| `payableAt` | date | 96% | 2026-01-31 .. 2026-11-15 |
| `payeeId` | objectId | 100% |  |
| `payeeType` | string | 100% | user |
| `payoutBatchId` | objectId | 21% |  |
| `period` | string | 96% | 2026-11, 2026-01, 2026-10, 2026-12 |
| `planSnapshot` | object | 100% |  |
| `planSnapshot.assignment` | object | 100% |  |
| `planSnapshot.assignment.level` | string | 100% | agency, user, default |
| `planSnapshot.assignment.targetKey` | string | 75% |  |
| `planSnapshot.code` | string | 100% |  |
| `planSnapshot.currency` | string | 100% | AED |
| `planSnapshot.effectiveFrom` | date | 100% | 2026-01-01 .. 2026-11-15 |
| `planSnapshot.effectiveTo` | date/null | 36% | 2026-02-01 .. 2026-02-01 |
| `planSnapshot.market` | string | 100% | rental, secondary, primary |
| `planSnapshot.name` | string | 100% |  |
| `planSnapshot.planId` | string | 100% |  |
| `planSnapshot.planVersionId` | string | 100% |  |
| `planSnapshot.rules` | array | 100% |  |
| `planSnapshot.rules[]` | object | 100% |  |
| `planSnapshot.rules[].active` | bool | 100% |  |
| `planSnapshot.rules[].allocationBasis` | string | 88% |  |
| `planSnapshot.rules[].basis` | string | 100% |  |
| `planSnapshot.rules[].calculationField` | string | 48% |  |
| `planSnapshot.rules[].cap` | int | 46% |  |
| `planSnapshot.rules[].createdAt` | date | 100% | 2026-10-01 .. 2026-11-15 |
| `planSnapshot.rules[].criteria` | object | 100% |  |
| `planSnapshot.rules[].customFields` | object | 0% |  |
| `planSnapshot.rules[].eligibleUserIds` | array | 46% |  |
| `planSnapshot.rules[].eligibleUserIds[]` | string | 46% |  |
| `planSnapshot.rules[].floor` | int | 36% |  |
| `planSnapshot.rules[].formula` | object | 100% |  |
| `planSnapshot.rules[].incentives` | array | 0% |  |
| `planSnapshot.rules[].libraryRuleId` | string | 88% |  |
| `planSnapshot.rules[].libraryVersion` | int | 88% |  |
| `planSnapshot.rules[].name` | string | 100% |  |
| `planSnapshot.rules[].overridePositions` | array | 23% |  |
| `planSnapshot.rules[].overridePositions[]` | object | 23% |  |
| `planSnapshot.rules[].payoutCadence` | string | 38% |  |
| `planSnapshot.rules[].priority` | int | 100% |  |
| `planSnapshot.rules[].ruleId` | string | 100% |  |
| `planSnapshot.rules[].ruleNumber` | string/null | 88% |  |
| `planSnapshot.rules[].ruleType` | string | 88% | base_commission, flat_bonus, manager_override |
| `planSnapshot.rules[].sourceObjectKey` | string | 100% |  |
| `planSnapshot.rules[].stopOnMatch` | bool | 100% |  |
| `planSnapshot.rules[].targetGate` | object | 36% |  |
| `planSnapshot.version` | int | 100% |  |
| `planVersionId` | objectId | 91% |  |
| `rate` | double/int | 80% |  |
| `retainedUntil` | date | 96% | 2033-01-15 .. 2033-11-15 |
| `ruleId` | objectId | 91% |  |
| `ruleLibraryVersionId` | objectId | 80% |  |
| `ruleTrace` | array | 91% |  |
| `ruleTrace[]` | object | 91% |  |
| `ruleTrace[].allocatedShareExactMinorUnits` | object | 71% |  |
| `ruleTrace[].allocatedShareExactMinorUnits.denominator` | string | 71% |  |
| `ruleTrace[].allocatedShareExactMinorUnits.numerator` | string | 71% |  |
| `ruleTrace[].allocationBasis` | string | 71% |  |
| `ruleTrace[].base` | string | 4% |  |
| `ruleTrace[].baseMinor` | int | 9% |  |
| `ruleTrace[].basis` | string | 82% |  |
| `ruleTrace[].basisAmount` | int/double | 82% |  |
| `ruleTrace[].basisMinorUnits` | int | 82% |  |
| `ruleTrace[].currency` | string | 82% | AED |
| `ruleTrace[].estimatedAmount` | int/double | 82% |  |
| `ruleTrace[].estimatedMinorUnits` | int | 82% |  |
| `ruleTrace[].exactMinorUnits` | object | 82% |  |
| `ruleTrace[].exactMinorUnits.denominator` | string | 82% |  |
| `ruleTrace[].exactMinorUnits.numerator` | string | 82% |  |
| `ruleTrace[].explanation` | string | 80% |  |
| `ruleTrace[].hierarchyNodeId` | string | 9% |  |
| `ruleTrace[].kind` | string | 9% | percentage |
| `ruleTrace[].managerChain` | array | 9% |  |
| `ruleTrace[].managerChain[]` | string | 9% |  |
| `ruleTrace[].matched` | bool | 82% |  |
| `ruleTrace[].name` | string | 91% |  |
| `ruleTrace[].payeeId` | string | 91% |  |
| `ruleTrace[].planName` | string | 91% |  |
| `ruleTrace[].planVersion` | int | 91% |  |
| `ruleTrace[].planVersionId` | string | 91% |  |
| `ruleTrace[].priority` | int | 82% |  |
| `ruleTrace[].rateApplied` | double/int | 71% |  |
| `ruleTrace[].ruleId` | string | 91% |  |
| `ruleTrace[].sourcePoolExactMinorUnits` | object | 71% |  |
| `ruleTrace[].sourcePoolExactMinorUnits.denominator` | string | 71% |  |
| `ruleTrace[].sourcePoolExactMinorUnits.numerator` | string | 71% |  |
| `ruleTrace[].sourceRole` | string | 9% | Team Member, Selling Agent |
| `ruleTrace[].sourceUserId` | string | 9% | 6ade222c77f9a1cbc23f6368, 6ade23098e0a5c4b3509bc02 |
| `ruleTrace[].status` | string | 82% | matched |
| `ruleTrace[].targetGate` | object | 14% |  |
| `ruleTrace[].targetGate.attainmentPercent` | double/int | 14% |  |
| `ruleTrace[].targetGate.period` | string | 14% | 2026-01 |
| `ruleTrace[].targetGate.periodType` | string | 14% | monthly |
| `ruleTrace[].targetGate.qualified` | bool | 14% |  |
| `ruleTrace[].targetGate.ratePercent` | double/int | 7% |  |
| `ruleTrace[].targetGate.targetIds` | array | 14% |  |
| `ruleTrace[].targetGate.targetIds[]` | string | 14% |  |
| `ruleTrace[].targetGate.unitCount` | int | 14% |  |
| `ruleTrace[].trace` | object | 82% |  |
| `ruleTrace[].trace.actual` | int/string | 21% |  |
| `ruleTrace[].trace.conditions` | array | 11% |  |
| `ruleTrace[].trace.conditions[]` | object | 11% |  |
| `ruleTrace[].trace.expected` | int/string | 21% |  |
| `ruleTrace[].trace.field` | string | 21% |  |
| `ruleTrace[].trace.kind` | string | 82% | group, condition |
| `ruleTrace[].trace.matched` | bool | 82% |  |
| `ruleTrace[].trace.operator` | string | 82% |  |
| `ruleTrace[].value` | int | 9% |  |
| `ruleVersion` | int | 91% |  |
| `salesOrderId` | objectId | 100% |  |
| `sourceObjectKey` | string | 96% |  |
| `sourceSnapshot` | object | 100% |  |
| `sourceSnapshot.agencyGrossSourceExactMinorUnits` | object | 91% |  |
| `sourceSnapshot.agencyGrossSourceExactMinorUnits.denominator` | string | 91% |  |
| `sourceSnapshot.agencyGrossSourceExactMinorUnits.numerator` | string | 91% |  |
| `sourceSnapshot.agencyGrossSourceMinor` | int | 91% |  |
| `sourceSnapshot.approvalRequestId` | string | 9% |  |
| `sourceSnapshot.baseMinor` | int | 7% |  |
| `sourceSnapshot.basis` | string | 4% |  |
| `sourceSnapshot.calculation` | string | 4% |  |
| `sourceSnapshot.capMinor` | null | 0% |  |
| `sourceSnapshot.coBrokeAgreementId` | string | 4% |  |
| `sourceSnapshot.coBrokeAgreementVersion` | int | 4% |  |
| `sourceSnapshot.coBrokeSplitPct` | int | 4% |  |
| `sourceSnapshot.commissionBasis` | string | 91% |  |
| `sourceSnapshot.commissionEligibleAt` | date | 91% | 2026-01-15 .. 2026-11-15 |
| `sourceSnapshot.customBasisFields` | object | 0% |  |
| `sourceSnapshot.deductionKind` | string | 7% | admin |
| `sourceSnapshot.documents` | array | 55% |  |
| `sourceSnapshot.documents[]` | object | 55% |  |
| `sourceSnapshot.documents[].createdAt` | date | 55% | 2026-10-12 .. 2026-11-13 |
| `sourceSnapshot.documents[].documentType` | string | 55% | listing_agreement, signed_mou, booking_form, id_passport, payment_proof |
| `sourceSnapshot.documents[].fileKey` | string | 55% |  |
| `sourceSnapshot.documents[].recordFileId` | string | 55% |  |
| `sourceSnapshot.documents[].retainedUntil` | date | 55% | 2033-01-15 .. 2033-11-13 |
| `sourceSnapshot.documents[].sourceObject` | string | 55% | SalesOrder |
| `sourceSnapshot.documents[].sourceRecordId` | string | 55% |  |
| `sourceSnapshot.effectiveAt` | date | 91% | 2026-01-15 .. 2026-11-15 |
| `sourceSnapshot.flatAmountMinor` | null | 0% |  |
| `sourceSnapshot.floorMinor` | null | 0% |  |
| `sourceSnapshot.listedByAgencyId` | string | 91% |  |
| `sourceSnapshot.listingAgentId` | null/string | 4% |  |
| `sourceSnapshot.market` | string | 91% | rental, secondary, primary |
| `sourceSnapshot.opportunityId` | string | 91% |  |
| `sourceSnapshot.opportunitySource` | string | 91% | crm, dealmatcher |
| `sourceSnapshot.participants` | array | 91% |  |
| `sourceSnapshot.participants[]` | object | 91% |  |
| `sourceSnapshot.participants[].role` | string | 91% |  |
| `sourceSnapshot.participants[].userId` | string | 91% |  |
| `sourceSnapshot.price` | int | 91% |  |
| `sourceSnapshot.ratePercent` | int | 7% |  |
| `sourceSnapshot.reason` | string | 2% |  |
| `sourceSnapshot.reasonCode` | string | 5% |  |
| `sourceSnapshot.referrerId` | null | 0% |  |
| `sourceSnapshot.regulatoryReferences` | object | 4% |  |
| `sourceSnapshot.regulatoryReferences.dldReference` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.offPlanRegistrationNumber` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.reraPermitNumber` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.titleDeedNumber` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.vatRegistrationNumber` | string | 0% |  |
| `sourceSnapshot.retainedUntil` | date | 91% | 2033-01-15 .. 2033-11-15 |
| `sourceSnapshot.salesOrderDate` | date | 91% | 2026-01-15 .. 2026-11-15 |
| `sourceSnapshot.salesOrderId` | string | 91% |  |
| `sourceSnapshot.sellingAgentId` | string/null | 66% |  |
| `sourceSnapshot.sequence` | int | 7% |  |
| `sourceSnapshot.sourceCommissionAmount` | int/double | 91% |  |
| `sourceSnapshot.sourceCommissionFlatAmount` | null | 0% |  |
| `sourceSnapshot.sourceCommissionMinor` | int | 91% |  |
| `sourceSnapshot.sourceCommissionRatePct` | int/double | 91% |  |
| `sourceSnapshot.sourceCommissionRateReason` | null | 0% |  |
| `sourceSnapshot.sourceCommissionRateSource` | string | 91% | rental_agreed_percent, secondary_agreed_percent, primary_agreed_percent |
| `sourceSnapshot.sourceCurrency` | string | 91% | AED |
| `sourceSnapshot.sourceTransactionId` | string | 2% | 6ae0dab01a4d5a7b22d2569c |
| `sourceSnapshot.totalPrice` | int/double | 91% |  |
| `sourceSnapshot.vatRatePercent` | int | 4% |  |
| `sourceSnapshot.vatTreatment` | string | 4% |  |
| `status` | string | 100% | approved, accrued, payable, pending_approval, paid |
| `updatedAt` | date | 100% | 2026-10-13 .. 2026-12-02 |

### icmstatements

10 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `adjustmentMinor` | int | 100% |  |
| `balanceMinor` | int | 100% |  |
| `createdAt` | date | 100% | 2026-10-14 .. 2026-11-05 |
| `currency` | string | 100% | AED |
| `deductionMinor` | int | 100% |  |
| `deliveredAt` | date | 100% | 2026-10-14 .. 2026-11-05 |
| `delivery` | array | 20% |  |
| `deliveryError` | string | 20% |  |
| `deliveryStatus` | string | 20% | skipped |
| `delivery[]` | object | 20% |  |
| `delivery[].at` | date | 20% | 2026-11-13 .. 2026-11-13 |
| `delivery[].channel` | string | 20% | email, whatsapp |
| `delivery[].error` | string | 20% |  |
| `delivery[].reason` | string | 10% |  |
| `delivery[].status` | string | 20% | skipped |
| `earnedMinor` | int | 100% |  |
| `finalizedAt` | date | 100% | 2026-10-14 .. 2026-11-05 |
| `finalizedBy` | objectId | 100% |  |
| `moneyScale` | string | 90% |  |
| `openingBalanceMinor` | int | 90% |  |
| `openingPeriodCreditIds` | array | 0% |  |
| `openingTransactionIds` | array | 20% |  |
| `openingTransactionIds[]` | objectId | 20% |  |
| `organizationId` | objectId | 100% |  |
| `paidMinor` | int | 100% |  |
| `payeeId` | objectId | 100% |  |
| `payeeType` | string | 100% | user |
| `period` | string | 100% | 2026-10, 2026-11, 2026-01 |
| `periodCreditIds` | array | 0% |  |
| `periodEnd` | date | 90% | 2026-02-01 .. 2026-12-01 |
| `periodStart` | date | 90% | 2026-01-01 .. 2026-11-01 |
| `runNumber` | int | 70% |  |
| `status` | string | 100% | finalized |
| `transactionIds` | array | 90% |  |
| `transactionIds[]` | objectId | 90% |  |
| `updatedAt` | date | 100% | 2026-10-14 .. 2026-11-13 |

### icmpayoutbatches

9 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `amountMinor` | int | 100% |  |
| `createdAt` | date | 100% | 2026-10-21 .. 2026-11-10 |
| `createdBy` | objectId | 100% |  |
| `currency` | string | 100% | AED |
| `destination` | string | 100% |  |
| `entityId` | objectId | 100% |  |
| `moneyScale` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `paidAt` | date | 22% | 2026-10-27 .. 2026-10-27 |
| `payeeId` | objectId | 100% |  |
| `payeeType` | string | 100% | user |
| `paymentReference` | string | 22% |  |
| `period` | string | 100% | 2026-10, 2026-11, 2026-01, 2026-10-01_2026-12-31 |
| `periodCreditIds` | array | 0% |  |
| `periodEnd` | date | 100% | 2026-02-01 .. 2027-01-01 |
| `periodStart` | date | 100% | 2026-01-01 .. 2026-11-01 |
| `requestKey` | string | 100% |  |
| `runNumber` | int | 78% |  |
| `status` | string | 100% | ready, paid |
| `transactionIds` | array | 100% |  |
| `transactionIds[]` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-10-21 .. 2026-11-10 |

### commissionplanversions

63 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `activatedAt` | date | 68% | 2026-10-01 .. 2026-11-22 |
| `activatedBy` | objectId | 68% |  |
| `archivedAt` | date | 10% | 2026-10-30 .. 2026-11-22 |
| `archivedBy` | objectId | 10% |  |
| `calculationField` | string | 98% |  |
| `calculationMode` | string | 97% | allocated |
| `code` | string | 100% |  |
| `createdAt` | date | 100% | 2026-10-01 .. 2026-11-26 |
| `createdBy` | objectId | 100% |  |
| `currency` | string | 100% | AED, USD |
| `deletedAt` | date | 6% | 2026-10-30 .. 2026-11-13 |
| `effectiveFrom` | date | 100% | 2026-01-01 .. 2026-11-26 |
| `effectiveTo` | date | 56% | 2026-02-01 .. 2026-12-10 |
| `entryCriteria` | object | 8% |  |
| `entryCriteria.conditions` | array | 6% |  |
| `entryCriteria.conditions[]` | object | 6% |  |
| `entryCriteria.conditions[].field` | string | 6% |  |
| `entryCriteria.conditions[].kind` | string | 6% | condition |
| `entryCriteria.conditions[].operator` | string | 6% |  |
| `entryCriteria.conditions[].value` | string | 6% |  |
| `entryCriteria.field` | string | 2% |  |
| `entryCriteria.kind` | string | 8% | group, condition |
| `entryCriteria.operator` | string | 8% |  |
| `entryCriteria.value` | string | 2% |  |
| `market` | string | 100% | both, primary, secondary, rental |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `planId` | objectId | 100% |  |
| `planNumber` | string | 97% |  |
| `recordTypeId` | string | 52% | primary, rental, secondary |
| `retainedUntil` | date | 14% | 2033-01-15 .. 2033-11-15 |
| `sourceObjectKey` | string | 98% |  |
| `status` | string | 100% | active, draft, archived |
| `updatedAt` | date | 100% | 2026-10-01 .. 2026-11-26 |
| `version` | int | 100% |  |
| `visibility` | string | 41% |  |

### commissionplanassignments

41 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-10-09 .. 2026-11-22 |
| `createdBy` | objectId | 100% |  |
| `effectiveFrom` | date | 100% | 2026-01-01 .. 2026-11-22 |
| `effectiveTo` | date | 76% | 2026-02-01 .. 2026-11-22 |
| `level` | string | 100% | agency, user, default, role, team |
| `organizationId` | objectId | 100% |  |
| `planVersionId` | objectId | 100% |  |
| `priority` | int | 100% |  |
| `targetKey` | string | 95% |  |
| `updatedAt` | date | 100% | 2026-10-12 .. 2026-11-22 |

### kpitargets

58 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-10-12 .. 2026-11-28 |
| `createdBy` | objectId | 100% |  |
| `creditBasis` | string | 100% |  |
| `currency` | string | 100% | AED |
| `customFields` | object | 0% |  |
| `marketTargets` | array | 7% |  |
| `marketTargets[]` | object | 7% |  |
| `marketTargets[].criteria` | object | 7% |  |
| `marketTargets[].criteria.conditions` | array | 7% |  |
| `marketTargets[].criteria.conditions[]` | object | 7% |  |
| `marketTargets[].criteria.kind` | string | 7% | group |
| `marketTargets[].criteria.operator` | string | 7% |  |
| `marketTargets[].market` | string | 7% | primary, rental |
| `marketTargets[].subTargets` | array | 0% |  |
| `marketTargets[].targetAmount` | double/int | 7% |  |
| `organizationId` | objectId | 100% |  |
| `period` | string | 100% |  |
| `periodType` | string | 100% | monthly |
| `recordTypeId` | string | 100% | primary, rental, secondary |
| `scope` | string | 93% |  |
| `subTargets` | array | 0% |  |
| `supersededByTargetIds` | array | 0% |  |
| `targetAmount` | int/double | 100% |  |
| `targetUnits` | int | 7% |  |
| `updatedAt` | date | 100% | 2026-10-12 .. 2026-11-28 |
| `userId` | objectId | 100% |  |
| `yearStartMonth` | int | 100% |  |

### paymentinstallments

174 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `amount` | int/double | 100% |  |
| `connectorStatus` | string | 100% | not_configured |
| `contractId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-07-11 .. 2026-12-08 |
| `currency` | string | 12% | USD |
| `dueDate` | date | 100% | 2026-07-11 .. 2027-09-28 |
| `index` | int | 100% |  |
| `invoiceId` | objectId | 11% |  |
| `kind` | string | 12% | one_time, subscription, amendment |
| `label` | string | 12% |  |
| `organizationId` | objectId | 100% |  |
| `paidAt` | date | 71% | 2026-07-15 .. 2026-11-22 |
| `periodEnd` | date | 7% | 2027-09-27 .. 2028-09-28 |
| `periodStart` | date | 7% | 2026-09-27 .. 2027-09-28 |
| `receiptId` | objectId | 71% |  |
| `status` | string | 100% | paid, pending |
| `taxAmount` | double/int | 12% |  |
| `taxRate` | int | 12% |  |
| `updatedAt` | date | 100% | 2026-07-11 .. 2026-12-08 |

### receipts

124 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `amount` | int/double | 100% |  |
| `contractId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-07-15 .. 2026-11-22 |
| `installmentId` | objectId | 100% |  |
| `issuedAt` | date | 100% | 2026-07-15 .. 2026-11-22 |
| `issuedBy` | objectId | 100% |  |
| `number` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-07-15 .. 2026-11-22 |

### taxinvoices

11 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `contractId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-27 .. 2026-12-08 |
| `createdBy` | objectId | 36% |  |
| `currency` | string | 100% | USD |
| `customer` | object | 100% |  |
| `customer.address` | string | 36% |  |
| `customer.legalName` | string | 100% |  |
| `customer.trn` | string | 100% |  |
| `dueDate` | date | 100% | 2026-09-27 .. 2026-12-08 |
| `fxRateToAED` | double | 100% |  |
| `installmentIds` | array | 100% |  |
| `installmentIds[]` | objectId | 100% |  |
| `issueDate` | date | 100% | 2026-09-27 .. 2026-12-08 |
| `lines` | array | 100% |  |
| `lines[]` | object | 100% |  |
| `lines[].description` | string | 100% |  |
| `lines[].kind` | string | 100% | one_time, subscription, amendment |
| `lines[].net` | int/double | 100% |  |
| `lines[].periodEnd` | date | 100% | 2027-09-27 .. 2027-12-07 |
| `lines[].periodStart` | date | 100% | 2026-09-27 .. 2026-12-08 |
| `lines[].quantity` | int | 100% |  |
| `lines[].tax` | double/int | 100% |  |
| `lines[].taxRate` | int | 100% |  |
| `lines[].unitPrice` | int/double | 100% |  |
| `number` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `paidAt` | date | 18% | 2026-10-14 .. 2026-11-22 |
| `status` | string | 100% | issued, paid |
| `subtotal` | int/double | 100% |  |
| `supplier` | object | 100% |  |
| `supplier.address` | string | 0% |  |
| `supplier.legalName` | string | 100% |  |
| `supplier.trn` | string | 0% |  |
| `supplyDate` | date | 100% | 2026-09-27 .. 2026-12-08 |
| `taxTotal` | double/int | 100% |  |
| `taxTotalAED` | double | 100% |  |
| `total` | double/int | 100% |  |
| `totalAED` | double | 100% |  |
| `type` | string | 100% | invoice |
| `updatedAt` | date | 100% | 2026-09-27 .. 2026-12-08 |

### contracts

53 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `amendments` | array | 6% |  |
| `amendments[]` | object | 6% |  |
| `amendments[]._id` | objectId | 6% |  |
| `amendments[].createdAt` | date | 6% | 2026-10-14 .. 2026-12-08 |
| `amendments[].createdBy` | objectId | 6% |  |
| `amendments[].effectiveDate` | date | 6% | 2026-10-14 .. 2026-12-08 |
| `amendments[].installmentId` | objectId | 6% |  |
| `amendments[].proratedAmount` | double | 6% |  |
| `amendments[].seatsAfter` | int | 6% |  |
| `amendments[].seatsDelta` | int | 6% |  |
| `autoRenew` | bool | 100% |  |
| `billingFrequency` | string | 53% | annual_upfront |
| `createdAt` | date | 100% | 2026-07-11 .. 2026-12-07 |
| `createdBy` | objectId | 72% |  |
| `currency` | string | 53% | USD |
| `durationMonths` | int | 100% |  |
| `endDate` | date | 100% | 2026-10-07 .. 2028-09-28 |
| `exclusivity` | bool | 100% |  |
| `featureOverrides` | object | 53% |  |
| `featureOverrides.add` | array | 0% |  |
| `featureOverrides.remove` | array | 0% |  |
| `grandfathered` | bool | 53% |  |
| `isTrial` | bool | 9% |  |
| `licenseSeats` | object | 100% |  |
| `licenseSeats.customer` | int | 100% |  |
| `licenseSeats.internal` | int | 100% |  |
| `licenseSeats.partner` | int | 100% |  |
| `limitOverrides` | object | 0% |  |
| `monthlyAmount` | int | 100% |  |
| `oneTimeCharges` | array | 13% |  |
| `oneTimeCharges[]` | object | 13% |  |
| `oneTimeCharges[]._id` | objectId | 13% |  |
| `oneTimeCharges[].amount` | int | 13% |  |
| `oneTimeCharges[].bandMinSeats` | int | 13% |  |
| `oneTimeCharges[].createdAt` | date | 13% | 2026-09-27 .. 2026-12-07 |
| `oneTimeCharges[].invoicedAt` | date | 2% | 2026-10-25 .. 2026-10-25 |
| `oneTimeCharges[].kind` | string | 13% | onboarding, onboarding_true_up |
| `oneTimeCharges[].label` | string | 13% |  |
| `oneTimeCharges[].listAmount` | int | 13% |  |
| `oneTimeCharges[].waivedPct` | int | 13% |  |
| `organizationId` | objectId | 100% |  |
| `planKey` | string | 100% |  |
| `renewalPricing` | string | 53% |  |
| `source` | string | 53% | grandfather, sales |
| `startDate` | date | 100% | 2026-07-11 .. 2026-12-07 |
| `status` | string | 100% | active, cancelled, expired |
| `taxRate` | int | 53% |  |
| `unitPriceOverride` | double | 2% |  |
| `updatedAt` | date | 100% | 2026-07-15 .. 2026-12-08 |


## Inventory - supply

### units

1409 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `address` | string | 94% |  |
| `addressLine2` | string/null | 2% |  |
| `agencyRef` | string | 1% |  |
| `agencyRefArchived` | string | 1% |  |
| `amenities` | array | 24% |  |
| `amenities[]` | objectId | 24% |  |
| `areaUnit` | string | 52% | sq_ft, sq_m |
| `areas` | object | 92% |  |
| `areas.builtUpArea` | double/int/null | 40% |  |
| `areas.terraceArea` | int | 3% |  |
| `areas.totalArea` | double/int | 92% |  |
| `areas.unitPlotArea` | int | 4% |  |
| `autoRenew` | bool | 1% |  |
| `availabilityStatus` | string | 0% | Unavailable, Available |
| `awards` | array | 0% |  |
| `brochures` | array | 0% |  |
| `building` | objectId | 33% |  |
| `buildingAliases` | array | 48% |  |
| `buildingAliases[]` | string | 48% |  |
| `buildingName` | string | 79% |  |
| `buildingNumber` | string/null | 10% |  |
| `city` | string | 98% |  |
| `communityName` | string/null | 54% |  |
| `constructionDetails` | object | 100% |  |
| `constructionDetails.updates` | array | 0% |  |
| `contact` | objectId | 15% |  |
| `contactInfo` | object | 8% |  |
| `contactInfo.email` | string | 2% |  |
| `contactInfo.firstName` | string | 4% |  |
| `contactInfo.lastName` | string | 4% |  |
| `contactInfo.phone` | string | 7% |  |
| `contentUpdatedAt` | date | 6% | 2026-11-17 .. 2026-12-08 |
| `country` | string | 59% |  |
| `counts` | object | 99% |  |
| `counts.balcony` | int | 46% |  |
| `counts.bathrooms` | int/null | 80% |  |
| `counts.bedrooms` | string/int/null | 95% |  |
| `counts.carParks` | int/null | 22% |  |
| `counts.kitchens` | int | 7% |  |
| `counts.livingRooms` | int/null | 6% |  |
| `counts.maidRooms` | int | 6% |  |
| `counts.parkingSpaces` | int | 44% |  |
| `counts.storeRooms` | int | 6% |  |
| `counts.studyRooms` | int | 6% |  |
| `counts.totalRooms` | int | 4% |  |
| `createdAt` | date | 100% | 2026-03-24 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `createdByRole` | string | 91% | agency_admin, admin, agency, agency_owner, community, agency_agent |
| `creditCharge` | object | 57% |  |
| `creditCharge.amount` | int | 5% |  |
| `creditCharge.captureLedgerId` | objectId | 1% |  |
| `creditCharge.ledgerId` | objectId | 5% |  |
| `creditCharge.permitNumber` | string | 3% |  |
| `creditCharge.state` | string | 57% |  |
| `creditCharge.updatedAt` | date | 5% | 2026-06-24 .. 2026-12-08 |
| `currency` | string | 100% | AED |
| `customAmenities` | array | 7% |  |
| `customAmenities[]` | string | 7% |  |
| `customDeveloperName` | string/null | 11% |  |
| `customProjectName` | string/null | 3% |  |
| `customUnitFeatures` | array | 0% |  |
| `declarations` | object | 100% |  |
| `declarations.affirmedVia` | object | 0% |  |
| `declarations.affirmedVia.acceptedAt` | date | 0% | 2026-12-03 .. 2026-12-03 |
| `declarations.affirmedVia.acceptedBy` | objectId | 0% |  |
| `declarations.affirmedVia.apiKeyId` | objectId | 0% |  |
| `declarations.affirmedVia.attestationVersion` | string | 0% |  |
| `declarations.affirmedVia.integrationId` | objectId | 0% |  |
| `declarations.hasApprovedBuildingPlan` | bool | 100% |  |
| `declarations.hasNocFromDeveloper` | bool | 100% |  |
| `declarations.hasOwnershipCertificate` | bool | 100% |  |
| `declarations.isVerified` | bool | 100% |  |
| `deletedAt` | date | 8% | 2026-03-25 .. 2026-12-03 |
| `description` | string/null | 96% |  |
| `developer` | objectId | 0% |  |
| `duplicateGroup` | null/string | 2% |  |
| `duplicateOf` | null | 0% |  |
| `emirate` | string | 48% |  |
| `exchangeListingId` | objectId | 2% |  |
| `expiresAt` | date | 2% | 2026-12-09 .. 2027-01-05 |
| `expiryWarningSentAt` | date | 0% | 2026-12-04 .. 2026-12-06 |
| `faqs` | array | 37% |  |
| `faqs[]` | object | 37% |  |
| `faqs[]._id` | objectId | 37% |  |
| `faqs[].answer` | string | 37% |  |
| `faqs[].question` | string | 37% |  |
| `floorNumber` | int | 9% |  |
| `floorPlans` | array | 2% |  |
| `floorPlans[]` | string | 2% |  |
| `freshnessScore` | int | 9% |  |
| `furnishingStatus` | string | 70% | Unfurnished, UnFurnished, Furnished, Semi-Furnished, PartiallyFurnished, Partially Furnished |
| `handoverQuarter` | int | 6% |  |
| `handoverYear` | int/null | 6% |  |
| `hasBeenRefunded` | bool | 52% |  |
| `importSource` | object | 46% |  |
| `importSource.externalId` | string | 46% |  |
| `importSource.importJobId` | objectId | 44% |  |
| `importSource.source` | string | 46% | file:xml, file:xlsx, file:csv, api |
| `isComplete` | bool | 100% |  |
| `isSandbox` | bool | 0% |  |
| `isSold` | bool | 100% |  |
| `keywords` | array | 0% |  |
| `landlordInfo` | object | 39% |  |
| `landlordInfo.landlordType` | string | 39% | ManagementCompany, Individual |
| `landlordInfo.managementCompany` | objectId | 39% |  |
| `lastRenewedAt` | date | 2% | 2026-10-27 .. 2026-12-06 |
| `lastSubstantiveUpdateAt` | date | 9% | 2026-06-24 .. 2026-12-08 |
| `latitude` | double/null | 82% |  |
| `listingId` | string | 96% |  |
| `listingQualityScore` | int | 50% |  |
| `locality` | string | 35% |  |
| `location` | object | 82% |  |
| `location.coordinates` | array | 82% |  |
| `location.coordinates[]` | double | 82% |  |
| `location.type` | string | 82% | Point |
| `locationId` | objectId | 99% |  |
| `locationPath` | array | 99% |  |
| `locationPath[]` | objectId | 99% |  |
| `locationTag` | object | 99% |  |
| `locationTag.at` | date | 99% | 2026-10-12 .. 2026-12-08 |
| `locationTag.by` | string | 99% |  |
| `locationTag.confidence` | double/int | 99% |  |
| `locationTag.reviewKey` | string | 38% |  |
| `locationTag.via` | string | 99% |  |
| `longitude` | double/null | 82% |  |
| `maintenanceCharges` | int/double | 3% |  |
| `manualOverrides` | array | 0% |  |
| `manualOverrides[]` | string | 0% |  |
| `media` | object | 100% |  |
| `media.brochures` | array | 0% |  |
| `media.brochures[]` | string | 0% |  |
| `media.contractNumber` | string/null | 44% |  |
| `media.documents` | object | 78% |  |
| `media.documents.contract` | array | 0% |  |
| `media.documents.noc` | array | 0% |  |
| `media.documents.noc[]` | string | 0% |  |
| `media.documents.oqood` | array | 3% |  |
| `media.documents.oqood[]` | string | 3% |  |
| `media.documents.other` | array | 2% |  |
| `media.documents.other[]` | string | 2% |  |
| `media.documents.registration` | array | 0% |  |
| `media.documents.registration[]` | string | 0% |  |
| `media.documents.soa` | array | 1% |  |
| `media.documents.soa[]` | string | 1% |  |
| `media.documents.spa` | array | 4% |  |
| `media.documents.spa[]` | string | 4% |  |
| `media.documents.titleDeed` | array | 4% |  |
| `media.documents.titleDeed[]` | string | 4% |  |
| `media.emiratesId` | array | 7% |  |
| `media.emiratesId[]` | string | 7% |  |
| `media.floorPlans` | array | 7% |  |
| `media.floorPlans[]` | string | 7% |  |
| `media.imageMeta` | array | 43% |  |
| `media.imageMeta[]` | object | 43% |  |
| `media.imageMeta[].isPrimary` | bool | 43% |  |
| `media.imageMeta[].order` | int | 43% |  |
| `media.imageMeta[].source` | string | 43% | import |
| `media.imageMeta[].url` | string | 43% |  |
| `media.images` | array | 59% |  |
| `media.images[]` | string | 59% |  |
| `media.mapLink` | string/null | 40% |  |
| `media.passport` | array | 2% |  |
| `media.passport[]` | string | 2% |  |
| `media.qrCode` | string/null | 6% |  |
| `media.tour360` | object | 6% |  |
| `media.tour360.images` | array | 0% |  |
| `media.tour360.images[]` | string | 0% |  |
| `media.tour360.url` | string | 0% |  |
| `media.videoLink` | string | 0% |  |
| `mediaPurgedAt` | date | 8% | 2026-08-16 .. 2026-10-13 |
| `mortgage` | object | 1% |  |
| `mortgage.bankName` | string | 1% |  |
| `mortgage.status` | string | 1% | Mortgaged, Free, Not mortgaged |
| `name` | string | 59% |  |
| `nearbyPlaces` | object | 61% |  |
| `nearbyPlaces.entertainment` | array | 60% |  |
| `nearbyPlaces.entertainment[]` | object | 60% |  |
| `nearbyPlaces.entertainment[].address` | string | 0% |  |
| `nearbyPlaces.entertainment[].approx` | bool | 6% |  |
| `nearbyPlaces.entertainment[].category` | string | 60% | entertainment |
| `nearbyPlaces.entertainment[].coordinates` | array | 60% |  |
| `nearbyPlaces.entertainment[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.entertainment[].distance` | int | 60% |  |
| `nearbyPlaces.entertainment[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.entertainment[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.entertainment[].icon_name` | string | 60% |  |
| `nearbyPlaces.entertainment[].name` | string | 60% |  |
| `nearbyPlaces.entertainment[].type` | string | 60% | museum, cinema, theater, entertainment |
| `nearbyPlaces.hotels` | array | 60% |  |
| `nearbyPlaces.hotels[]` | object | 60% |  |
| `nearbyPlaces.hotels[].address` | string | 0% |  |
| `nearbyPlaces.hotels[].approx` | bool | 6% |  |
| `nearbyPlaces.hotels[].category` | string | 60% | hotels |
| `nearbyPlaces.hotels[].coordinates` | array | 60% |  |
| `nearbyPlaces.hotels[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.hotels[].distance` | int | 60% |  |
| `nearbyPlaces.hotels[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.hotels[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.hotels[].icon_name` | string | 60% |  |
| `nearbyPlaces.hotels[].name` | string | 60% |  |
| `nearbyPlaces.hotels[].type` | string | 60% | lodging, hotel |
| `nearbyPlaces.lastUpdated` | string/date | 30% | 2026-08-12 .. 2026-12-03 |
| `nearbyPlaces.medical` | array | 60% |  |
| `nearbyPlaces.medical[]` | object | 60% |  |
| `nearbyPlaces.medical[].address` | string | 0% |  |
| `nearbyPlaces.medical[].approx` | bool | 6% |  |
| `nearbyPlaces.medical[].category` | string | 60% | medical |
| `nearbyPlaces.medical[].coordinates` | array | 60% |  |
| `nearbyPlaces.medical[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.medical[].distance` | int | 60% |  |
| `nearbyPlaces.medical[].drivingDistance` | int | 30% |  |
| `nearbyPlaces.medical[].drivingDuration` | int | 30% |  |
| `nearbyPlaces.medical[].icon_name` | string | 60% |  |
| `nearbyPlaces.medical[].name` | string | 60% |  |
| `nearbyPlaces.medical[].type` | string | 60% | pharmacy, clinic, hospital |
| `nearbyPlaces.mosques` | array | 60% |  |
| `nearbyPlaces.mosques[]` | object | 60% |  |
| `nearbyPlaces.mosques[].address` | string | 0% |  |
| `nearbyPlaces.mosques[].approx` | bool | 6% |  |
| `nearbyPlaces.mosques[].category` | string | 60% | mosques |
| `nearbyPlaces.mosques[].coordinates` | array | 60% |  |
| `nearbyPlaces.mosques[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.mosques[].distance` | int | 60% |  |
| `nearbyPlaces.mosques[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.mosques[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.mosques[].icon_name` | string | 60% |  |
| `nearbyPlaces.mosques[].name` | string | 60% |  |
| `nearbyPlaces.mosques[].type` | string | 60% | mosque, place_of_worship |
| `nearbyPlaces.parks` | array | 60% |  |
| `nearbyPlaces.parks[]` | object | 60% |  |
| `nearbyPlaces.parks[].address` | string | 0% |  |
| `nearbyPlaces.parks[].approx` | bool | 6% |  |
| `nearbyPlaces.parks[].category` | string | 60% | parks |
| `nearbyPlaces.parks[].coordinates` | array | 60% |  |
| `nearbyPlaces.parks[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.parks[].distance` | int | 60% |  |
| `nearbyPlaces.parks[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.parks[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.parks[].icon_name` | string | 60% |  |
| `nearbyPlaces.parks[].name` | string | 60% |  |
| `nearbyPlaces.parks[].type` | string | 60% | park |
| `nearbyPlaces.petrol` | array | 60% |  |
| `nearbyPlaces.petrol[]` | object | 60% |  |
| `nearbyPlaces.petrol[].address` | string | 0% |  |
| `nearbyPlaces.petrol[].approx` | bool | 6% |  |
| `nearbyPlaces.petrol[].category` | string | 60% | petrol |
| `nearbyPlaces.petrol[].coordinates` | array | 60% |  |
| `nearbyPlaces.petrol[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.petrol[].distance` | int | 60% |  |
| `nearbyPlaces.petrol[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.petrol[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.petrol[].icon_name` | string | 60% |  |
| `nearbyPlaces.petrol[].name` | string | 60% |  |
| `nearbyPlaces.petrol[].type` | string | 60% | gas_station |
| `nearbyPlaces.restaurants` | array | 61% |  |
| `nearbyPlaces.restaurants[]` | object | 61% |  |
| `nearbyPlaces.restaurants[].address` | string | 0% |  |
| `nearbyPlaces.restaurants[].approx` | bool | 7% |  |
| `nearbyPlaces.restaurants[].category` | string | 61% | restaurants |
| `nearbyPlaces.restaurants[].coordinates` | array | 61% |  |
| `nearbyPlaces.restaurants[].coordinates[]` | double | 61% |  |
| `nearbyPlaces.restaurants[].distance` | int | 61% |  |
| `nearbyPlaces.restaurants[].drivingDistance` | int | 30% |  |
| `nearbyPlaces.restaurants[].drivingDuration` | int | 30% |  |
| `nearbyPlaces.restaurants[].icon_name` | string | 61% |  |
| `nearbyPlaces.restaurants[].name` | string | 61% |  |
| `nearbyPlaces.restaurants[].type` | string | 61% | restaurant, cafe |
| `nearbyPlaces.schools` | array | 60% |  |
| `nearbyPlaces.schools[]` | object | 60% |  |
| `nearbyPlaces.schools[].address` | string | 0% |  |
| `nearbyPlaces.schools[].approx` | bool | 6% |  |
| `nearbyPlaces.schools[].category` | string | 60% | schools |
| `nearbyPlaces.schools[].coordinates` | array | 60% |  |
| `nearbyPlaces.schools[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.schools[].distance` | int | 60% |  |
| `nearbyPlaces.schools[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.schools[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.schools[].icon_name` | string | 60% |  |
| `nearbyPlaces.schools[].name` | string | 60% |  |
| `nearbyPlaces.schools[].type` | string | 60% | school, university |
| `nearbyPlaces.shopping` | array | 60% |  |
| `nearbyPlaces.shopping[]` | object | 60% |  |
| `nearbyPlaces.shopping[].address` | string | 0% |  |
| `nearbyPlaces.shopping[].approx` | bool | 6% |  |
| `nearbyPlaces.shopping[].category` | string | 60% | shopping |
| `nearbyPlaces.shopping[].coordinates` | array | 60% |  |
| `nearbyPlaces.shopping[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.shopping[].distance` | int | 60% |  |
| `nearbyPlaces.shopping[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.shopping[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.shopping[].icon_name` | string | 60% |  |
| `nearbyPlaces.shopping[].name` | string | 60% |  |
| `nearbyPlaces.shopping[].type` | string | 60% | mall, shopping_mall |
| `nearbyPlaces.sports` | array | 60% |  |
| `nearbyPlaces.sports[]` | object | 60% |  |
| `nearbyPlaces.sports[].address` | string | 0% |  |
| `nearbyPlaces.sports[].approx` | bool | 6% |  |
| `nearbyPlaces.sports[].category` | string | 60% | sports |
| `nearbyPlaces.sports[].coordinates` | array | 60% |  |
| `nearbyPlaces.sports[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.sports[].distance` | int | 60% |  |
| `nearbyPlaces.sports[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.sports[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.sports[].icon_name` | string | 60% |  |
| `nearbyPlaces.sports[].name` | string | 60% |  |
| `nearbyPlaces.sports[].type` | string | 60% | sports, gym, fitness_center |
| `nearbyPlaces.transport` | array | 60% |  |
| `nearbyPlaces.transport[]` | object | 60% |  |
| `nearbyPlaces.transport[].address` | string | 0% |  |
| `nearbyPlaces.transport[].approx` | bool | 6% |  |
| `nearbyPlaces.transport[].category` | string | 60% | transport |
| `nearbyPlaces.transport[].coordinates` | array | 60% |  |
| `nearbyPlaces.transport[].coordinates[]` | double | 60% |  |
| `nearbyPlaces.transport[].distance` | int | 60% |  |
| `nearbyPlaces.transport[].drivingDistance` | int | 29% |  |
| `nearbyPlaces.transport[].drivingDuration` | int | 29% |  |
| `nearbyPlaces.transport[].icon_name` | string | 60% |  |
| `nearbyPlaces.transport[].name` | string | 60% |  |
| `nearbyPlaces.transport[].type` | string | 60% | bus_station, public_transportation_station, train_station |
| `normalizedBuilding` | string | 88% |  |
| `normalizedUnit` | string | 11% |  |
| `occupantStatus` | string | 1% | Vacant |
| `offersCount` | int | 100% |  |
| `openForDeals` | bool | 9% |  |
| `organizationId` | objectId | 52% |  |
| `originalPrice` | int | 3% |  |
| `ownerIdentityMatchedBy` | string | 1% |  |
| `ownershipStatus` | string | 100% | unverified, pending |
| `paymentPlan` | object/null | 93% |  |
| `paymentPlan.customDetails` | string | 3% |  |
| `paymentPlan.installmentMilestones` | array | 3% |  |
| `paymentPlan.installmentMilestones[]` | object | 3% |  |
| `paymentPlan.installmentMilestones[]._id` | objectId | 3% |  |
| `paymentPlan.installmentMilestones[].dueDate` | string | 3% |  |
| `paymentPlan.installmentMilestones[].name` | string | 3% |  |
| `paymentPlan.installmentMilestones[].percentage` | int/double | 3% |  |
| `paymentPlan.installmentMilestones[].status` | string | 1% | paid, unpaid |
| `paymentPlan.installmentSchedule` | string | 3% |  |
| `paymentPlan.paymentType` | string | 12% | FullPayment, Installment |
| `price` | int/double | 44% |  |
| `priceDetails` | object | 100% |  |
| `priceDetails.additionalCostsPaid` | int | 100% |  |
| `priceDetails.discountedPrice` | int/double | 3% |  |
| `priceDetails.dldFeePercentage` | int | 100% |  |
| `priceDetails.nocPrice` | int | 3% |  |
| `priceDetails.originalPrice` | int/double | 10% |  |
| `priceDetails.percentagePaid` | int | 4% |  |
| `priceDetails.priceHistory` | array | 0% |  |
| `priceDetails.projected` | array | 0% |  |
| `priceDetails.sellingPrice` | int/double | 6% |  |
| `priceDetails.serviceCharges` | int/double | 4% |  |
| `project` | objectId | 1% |  |
| `propertyOwners` | array | 1% |  |
| `propertyOwners[]` | object | 1% |  |
| `propertyOwners[]._id` | objectId | 1% |  |
| `propertyOwners[].email` | string | 0% |  |
| `propertyOwners[].idNumber` | string | 1% |  |
| `propertyOwners[].idType` | string | 1% | dld-owner, eid, unknown |
| `propertyOwners[].name` | string | 1% |  |
| `propertyOwners[].phone` | string | 0% |  |
| `propertyOwners[].sharedAreaSqM` | double/int | 1% |  |
| `propertyOwners[].source` | string | 1% | title-deed, spa |
| `propertyStatus` | string | 98% | Ready, Off Plan, Under Construction |
| `propertyUsage` | string | 57% | Residential, Commercial |
| `publishStatus` | string | 100% |  |
| `publishedAt` | date | 21% | 2026-07-10 .. 2026-12-03 |
| `purchaserEmiratesIds` | array | 8% |  |
| `purchaserEmiratesIds[]` | string | 8% |  |
| `purchaserNames` | array | 6% |  |
| `purchaserNames[]` | string | 6% |  |
| `purchaserPassportNumbers` | array | 3% |  |
| `purchaserPassportNumbers[]` | string | 3% |  |
| `qualityRequirements` | array | 9% |  |
| `qualityRequirements[]` | string | 9% |  |
| `qualityTier` | string | 9% | standard, incomplete |
| `renewalCount` | int | 50% |  |
| `rentalAnalytics` | object | 100% |  |
| `rentalAnalytics.rentTrend` | array | 0% |  |
| `rentalPricing` | object | 56% |  |
| `rentalPricing.adminFee` | string | 15% |  |
| `rentalPricing.cheques` | int | 39% |  |
| `rentalPricing.frequency` | string | 45% | Yearly, Monthly, Weekly |
| `rentalPricing.rentAnnual` | int | 54% |  |
| `rentalPricing.rentDaily` | int | 0% |  |
| `rentalPricing.rentMonthly` | double/int | 23% |  |
| `rentalPricing.rentWeekly` | int | 1% |  |
| `rentalPricing.securityDeposit` | string | 12% |  |
| `rentalTerms` | object | 100% |  |
| `rentalTerms.availableFrom` | date | 25% | 2025-01-01 .. 2027-02-03 |
| `rentalTerms.ejariRequired` | bool | 100% |  |
| `rentalTerms.parking` | string | 0% |  |
| `rentalTerms.readyToMove` | bool | 100% |  |
| `rentalTerms.reraPermitNumber` | string | 0% |  |
| `rentalTerms.utilitiesIncluded` | object | 100% |  |
| `rentalTerms.utilitiesIncluded.chiller` | string | 100% |  |
| `rentalTerms.utilitiesIncluded.electricity` | string | 100% | Separate, Included |
| `rentalTerms.utilitiesIncluded.internet` | string | 100% |  |
| `rentalTerms.utilitiesIncluded.water` | string | 100% |  |
| `resaleStatus` | string | 100% | Secondary, Primary |
| `searchPlaceKeys` | array | 4% |  |
| `searchPlaceKeys[]` | string | 4% |  |
| `searchPriceNumber` | int | 4% |  |
| `slug` | string | 100% |  |
| `state` | string | 37% |  |
| `status` | string | 100% | Available, Unavailable, Sold |
| `statusReason` | string | 19% |  |
| `title` | string | 92% |  |
| `titleDeedMeta` | object | 1% |  |
| `titleDeedMeta.floorNumberRaw` | string | 0% |  |
| `titleDeedMeta.issueDate` | string | 1% |  |
| `titleDeedMeta.issuingAuthority` | string | 1% |  |
| `titleDeedMeta.landRegistrationNumber` | string | 1% |  |
| `titleDeedMeta.plotNumber` | string | 0% |  |
| `titleDeedMeta.titleDeedNumber` | string | 1% |  |
| `totalArea` | string | 7% |  |
| `transactionType` | string | 100% | rental, resale |
| `unitDirection` | string | 0% |  |
| `unitFeatures` | array | 8% |  |
| `unitFeatures[]` | string | 8% |  |
| `unitImages` | array | 4% |  |
| `unitImages[]` | string | 4% |  |
| `unitNumber` | string/null | 11% |  |
| `unitType` | string | 100% |  |
| `unitView` | string | 1% |  |
| `units` | array | 39% |  |
| `units[]` | object | 39% |  |
| `units[]._id` | objectId | 39% |  |
| `units[].availabilityCount` | int/null | 39% |  |
| `units[].bathrooms` | int/null | 10% |  |
| `units[].bedrooms` | string/null | 34% |  |
| `units[].design` | string | 0% |  |
| `units[].features` | array | 7% |  |
| `units[].features[]` | string | 7% |  |
| `units[].floorPlan` | object | 39% |  |
| `units[].floorPlan.fullImage` | string | 0% |  |
| `units[].floorPlan.thumbnail` | string | 0% |  |
| `units[].rentAnnual` | int | 37% |  |
| `units[].rentDaily` | null | 0% |  |
| `units[].rentMonthly` | double/int/null | 22% |  |
| `units[].rentWeekly` | int/null | 0% |  |
| `units[].size` | double/int/null | 27% |  |
| `units[].subType` | string | 39% | Apartment, Retail, Villa, Office space, Townhouse, Duplex, Penthouse |
| `units[].unitNo` | string | 39% |  |
| `units[].unitType` | string | 39% | Apartment, Retail, Villa, Office space, Townhouse, Duplex, Penthouse |
| `unpublishedAt` | date | 1% | 2026-07-22 .. 2026-12-03 |
| `updatedAt` | date | 100% | 2026-04-26 .. 2026-12-08 |
| `videoLink` | string | 0% |  |

### projects

453 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `address` | object | 89% |  |
| `address.addressLine1` | string | 89% |  |
| `address.addressLine2` | string | 87% |  |
| `admDldFee` | int/double/null | 26% |  |
| `amenities` | array | 98% |  |
| `amenities[]` | objectId | 98% |  |
| `awards` | array | 0% |  |
| `city` | string | 99% |  |
| `completionPercentage` | int | 100% |  |
| `connectivity` | object | 99% |  |
| `connectivity.airport` | string | 2% |  |
| `connectivity.city` | string | 2% |  |
| `connectivity.downtown` | string | 2% |  |
| `constructionStartDate` | null/date | 2% | 2023-05-01 .. 2025-06-27 |
| `constructionUpdates` | array | 0% |  |
| `country` | string | 99% |  |
| `createdAt` | date | 100% | 2025-02-20 .. 2026-10-04 |
| `createdBy` | objectId | 95% |  |
| `createdByRole` | string | 95% | admin, editor, developer, user |
| `currency` | string | 100% | AED |
| `deletedAt` | null/date | 0% | 2026-10-04 .. 2026-10-04 |
| `description` | string | 100% |  |
| `disabled` | bool | 100% |  |
| `externalRefs` | object | 1% |  |
| `externalRefs.bayutProjectId` | int | 1% |  |
| `faqs` | array | 96% |  |
| `faqs[]` | object | 96% |  |
| `faqs[]._id` | objectId | 96% |  |
| `faqs[].answer` | string | 96% |  |
| `faqs[].question` | string | 96% |  |
| `featured` | bool | 98% |  |
| `galleryLinks` | array | 98% |  |
| `galleryLinks[]` | string | 98% |  |
| `greenBuildingCertification` | string | 0% |  |
| `handover` | object | 100% |  |
| `handover.quarter` | int | 98% |  |
| `handover.year` | int | 100% |  |
| `importMeta` | object | 1% |  |
| `importMeta.importedAt` | date | 1% | 2026-10-04 .. 2026-10-04 |
| `importMeta.importedBy` | objectId | 1% |  |
| `importMeta.source` | string | 1% | bayut |
| `importMeta.sourceUrl` | string | 1% |  |
| `inventoryStatus` | string | 30% | Available, Coming Soon |
| `latitude` | double/int | 100% |  |
| `listingId` | string | 100% |  |
| `locality` | string | 58% |  |
| `localityForStats` | string | 96% |  |
| `location` | object | 98% |  |
| `location.coordinates` | array | 98% |  |
| `location.coordinates[]` | double | 98% |  |
| `location.type` | string | 98% | Point |
| `locationId` | objectId | 98% |  |
| `locationPath` | array | 98% |  |
| `locationPath[]` | objectId | 98% |  |
| `locationTag` | object | 98% |  |
| `locationTag.at` | date | 98% | 2026-10-12 .. 2026-10-28 |
| `locationTag.by` | string | 98% |  |
| `locationTag.confidence` | double/int | 98% |  |
| `locationTag.reviewKey` | string | 33% |  |
| `locationTag.via` | string | 98% |  |
| `longitude` | double/int | 100% |  |
| `mapLink` | string | 99% |  |
| `masterDeveloper` | objectId | 100% |  |
| `name` | string | 100% |  |
| `nearByPlacesTest` | array | 0% |  |
| `nearbyPlaces` | object/array | 97% |  |
| `nearbyPlaces.entertainment` | array | 56% |  |
| `nearbyPlaces.entertainment[]` | object | 56% |  |
| `nearbyPlaces.entertainment[].address` | string | 0% |  |
| `nearbyPlaces.entertainment[].category` | string | 56% | entertainment, arts_and_entertainment |
| `nearbyPlaces.entertainment[].coordinates` | array | 56% |  |
| `nearbyPlaces.entertainment[].coordinates[]` | double | 56% |  |
| `nearbyPlaces.entertainment[].distance` | int/double | 56% |  |
| `nearbyPlaces.entertainment[].drivingDistance` | double | 8% |  |
| `nearbyPlaces.entertainment[].drivingDuration` | double | 8% |  |
| `nearbyPlaces.entertainment[].icon_name` | string | 56% |  |
| `nearbyPlaces.entertainment[].name` | string | 56% |  |
| `nearbyPlaces.entertainment[].type` | string | 56% |  |
| `nearbyPlaces.hotels` | array | 70% |  |
| `nearbyPlaces.hotels[]` | object | 70% |  |
| `nearbyPlaces.hotels[].address` | string | 0% |  |
| `nearbyPlaces.hotels[].category` | string | 70% | hotels, lodging |
| `nearbyPlaces.hotels[].coordinates` | array | 70% |  |
| `nearbyPlaces.hotels[].coordinates[]` | double | 70% |  |
| `nearbyPlaces.hotels[].distance` | int/double | 70% |  |
| `nearbyPlaces.hotels[].drivingDistance` | double/int | 22% |  |
| `nearbyPlaces.hotels[].drivingDuration` | double | 22% |  |
| `nearbyPlaces.hotels[].icon_name` | string | 70% |  |
| `nearbyPlaces.hotels[].name` | string | 70% |  |
| `nearbyPlaces.hotels[].type` | string | 70% | lodging, hotel, Hotel, Guest House, Motel, Resort, Hostel |
| `nearbyPlaces.lastUpdated` | string | 50% |  |
| `nearbyPlaces.medical` | array | 67% |  |
| `nearbyPlaces.medical[]` | object | 67% |  |
| `nearbyPlaces.medical[].address` | string | 0% |  |
| `nearbyPlaces.medical[].category` | string | 67% | medical |
| `nearbyPlaces.medical[].coordinates` | array | 67% |  |
| `nearbyPlaces.medical[].coordinates[]` | double | 67% |  |
| `nearbyPlaces.medical[].distance` | int/double | 67% |  |
| `nearbyPlaces.medical[].drivingDistance` | double/int | 19% |  |
| `nearbyPlaces.medical[].drivingDuration` | double/int | 19% |  |
| `nearbyPlaces.medical[].icon_name` | string | 67% |  |
| `nearbyPlaces.medical[].name` | string | 67% |  |
| `nearbyPlaces.medical[].type` | string | 67% | pharmacy, clinic, hospital, Pharmacy, Clinic, Hospital, Dentist, Doctors |
| `nearbyPlaces.mosques` | array | 46% |  |
| `nearbyPlaces.mosques[]` | object | 46% |  |
| `nearbyPlaces.mosques[].address` | string | 0% |  |
| `nearbyPlaces.mosques[].category` | string | 46% | mosques |
| `nearbyPlaces.mosques[].coordinates` | array | 46% |  |
| `nearbyPlaces.mosques[].coordinates[]` | double | 46% |  |
| `nearbyPlaces.mosques[].distance` | int | 46% |  |
| `nearbyPlaces.mosques[].icon_name` | string | 46% |  |
| `nearbyPlaces.mosques[].name` | string | 46% |  |
| `nearbyPlaces.mosques[].type` | string | 46% | mosque, place_of_worship |
| `nearbyPlaces.parks` | array | 71% |  |
| `nearbyPlaces.parks[]` | object | 71% |  |
| `nearbyPlaces.parks[].address` | string | 0% |  |
| `nearbyPlaces.parks[].category` | string | 71% | parks, park_like |
| `nearbyPlaces.parks[].coordinates` | array | 71% |  |
| `nearbyPlaces.parks[].coordinates[]` | double | 71% |  |
| `nearbyPlaces.parks[].distance` | int/double | 71% |  |
| `nearbyPlaces.parks[].drivingDistance` | double | 24% |  |
| `nearbyPlaces.parks[].drivingDuration` | double | 24% |  |
| `nearbyPlaces.parks[].icon_name` | string | 71% |  |
| `nearbyPlaces.parks[].name` | string | 71% |  |
| `nearbyPlaces.parks[].type` | string | 71% |  |
| `nearbyPlaces.petrol` | array | 46% |  |
| `nearbyPlaces.petrol[]` | object | 46% |  |
| `nearbyPlaces.petrol[].address` | string | 0% |  |
| `nearbyPlaces.petrol[].category` | string | 46% | petrol |
| `nearbyPlaces.petrol[].coordinates` | array | 46% |  |
| `nearbyPlaces.petrol[].coordinates[]` | double | 46% |  |
| `nearbyPlaces.petrol[].distance` | int | 46% |  |
| `nearbyPlaces.petrol[].icon_name` | string | 46% |  |
| `nearbyPlaces.petrol[].name` | string | 46% |  |
| `nearbyPlaces.petrol[].type` | string | 46% | gas_station |
| `nearbyPlaces.restaurants` | array | 48% |  |
| `nearbyPlaces.restaurants[]` | object | 48% |  |
| `nearbyPlaces.restaurants[].address` | string | 0% |  |
| `nearbyPlaces.restaurants[].category` | string | 48% | restaurants |
| `nearbyPlaces.restaurants[].coordinates` | array | 48% |  |
| `nearbyPlaces.restaurants[].coordinates[]` | double | 48% |  |
| `nearbyPlaces.restaurants[].distance` | int | 48% |  |
| `nearbyPlaces.restaurants[].icon_name` | string | 48% |  |
| `nearbyPlaces.restaurants[].name` | string | 48% |  |
| `nearbyPlaces.restaurants[].type` | string | 48% | restaurant, cafe, food |
| `nearbyPlaces.schools` | array | 57% |  |
| `nearbyPlaces.schools[]` | object | 57% |  |
| `nearbyPlaces.schools[].address` | string | 0% |  |
| `nearbyPlaces.schools[].category` | string | 57% | schools, education |
| `nearbyPlaces.schools[].coordinates` | array | 57% |  |
| `nearbyPlaces.schools[].coordinates[]` | double | 57% |  |
| `nearbyPlaces.schools[].distance` | int/double | 57% |  |
| `nearbyPlaces.schools[].drivingDistance` | double | 9% |  |
| `nearbyPlaces.schools[].drivingDuration` | double | 9% |  |
| `nearbyPlaces.schools[].icon_name` | string | 57% |  |
| `nearbyPlaces.schools[].name` | string | 57% |  |
| `nearbyPlaces.schools[].type` | string | 57% | school, university, School, Kindergarten, University |
| `nearbyPlaces.shopping` | array | 78% |  |
| `nearbyPlaces.shopping[]` | object | 78% |  |
| `nearbyPlaces.shopping[].address` | string | 0% |  |
| `nearbyPlaces.shopping[].category` | string | 78% | shopping, store_like |
| `nearbyPlaces.shopping[].coordinates` | array | 78% |  |
| `nearbyPlaces.shopping[].coordinates[]` | double | 78% |  |
| `nearbyPlaces.shopping[].distance` | int/double | 78% |  |
| `nearbyPlaces.shopping[].drivingDistance` | double/int | 32% |  |
| `nearbyPlaces.shopping[].drivingDuration` | double/int | 32% |  |
| `nearbyPlaces.shopping[].icon_name` | string | 78% |  |
| `nearbyPlaces.shopping[].name` | string | 78% |  |
| `nearbyPlaces.shopping[].type` | string | 78% |  |
| `nearbyPlaces.sports` | array | 76% |  |
| `nearbyPlaces.sports[]` | object | 76% |  |
| `nearbyPlaces.sports[].address` | string | 0% |  |
| `nearbyPlaces.sports[].category` | string | 76% | sports, sport_and_leisure |
| `nearbyPlaces.sports[].coordinates` | array | 76% |  |
| `nearbyPlaces.sports[].coordinates[]` | double | 76% |  |
| `nearbyPlaces.sports[].distance` | int/double | 76% |  |
| `nearbyPlaces.sports[].drivingDistance` | double | 28% |  |
| `nearbyPlaces.sports[].drivingDuration` | double | 28% |  |
| `nearbyPlaces.sports[].icon_name` | string | 76% |  |
| `nearbyPlaces.sports[].name` | string | 76% |  |
| `nearbyPlaces.sports[].type` | string | 76% |  |
| `nearbyPlaces.transport` | array | 48% |  |
| `nearbyPlaces.transport[]` | object | 48% |  |
| `nearbyPlaces.transport[].address` | string | 0% |  |
| `nearbyPlaces.transport[].category` | string | 48% | transport |
| `nearbyPlaces.transport[].coordinates` | array | 48% |  |
| `nearbyPlaces.transport[].coordinates[]` | double | 48% |  |
| `nearbyPlaces.transport[].distance` | int | 48% |  |
| `nearbyPlaces.transport[].icon_name` | string | 48% |  |
| `nearbyPlaces.transport[].name` | string | 48% |  |
| `nearbyPlaces.transport[].type` | string | 48% | bus_station, train_station, airport |
| `offPlanRegistrationNumber` | string | 0% |  |
| `paymentPlanDetails` | object | 100% |  |
| `paymentPlanDetails.customDetails` | string | 0% |  |
| `paymentPlanDetails.downPaymentPercentage` | int | 1% |  |
| `paymentPlanDetails.handoverPercentage` | int | 1% |  |
| `paymentPlanDetails.installmentSchedule` | string | 0% |  |
| `paymentPlanDetails.milestones` | array | 97% |  |
| `paymentPlanDetails.milestones[]` | object | 97% |  |
| `paymentPlanDetails.milestones[]._id` | objectId | 97% |  |
| `paymentPlanDetails.milestones[].dueDate` | null/date | 1% | 2024-04-01 .. 2031-06-01 |
| `paymentPlanDetails.milestones[].name` | string | 97% |  |
| `paymentPlanDetails.milestones[].percentage` | int/double | 97% |  |
| `paymentPlanDetails.paymentType` | string | 1% | Installment |
| `paymentPlanHeading` | string | 1% |  |
| `paymentPlanVisibility` | bool | 99% |  |
| `priority` | int | 98% |  |
| `projectArea` | int/null/double | 33% |  |
| `projectAreaUnit` | string | 99% | sq_ft, sq_m |
| `projectDocuments` | object | 100% |  |
| `projectDocuments.brochures` | array | 1% |  |
| `projectDocuments.brochures[]` | string | 1% |  |
| `projectDocuments.floorPlans` | array/object | 100% |  |
| `projectDocuments.floorPlans.downloadEnabled` | bool | 100% |  |
| `projectDocuments.floorPlans.images` | array | 34% |  |
| `projectDocuments.floorPlans.images[]` | object | 34% |  |
| `projectDocuments.floorPlans.pdfUrl` | string | 0% |  |
| `projectDocuments.municipalCopies` | array | 0% |  |
| `projectFeatures` | array | 1% |  |
| `projectFeatures[]` | string | 1% |  |
| `projectLocation` | string | 51% |  |
| `projectStatus` | string | 100% | Off Plan, Under Construction, Completed, Draft |
| `projectType` | string | 100% | Residential, Mixed-use, Commercial |
| `projectUnitAreaUnit` | string | 100% | sq_ft |
| `propertyType` | string | 100% |  |
| `qualityRequirements` | array | 1% |  |
| `qualityRequirements[]` | string | 1% |  |
| `qualityTier` | string | 1% | standard |
| `regulatoryInfo` | object | 100% |  |
| `regulatoryInfo.approvals` | array | 0% |  |
| `regulatoryInfo.qrCodeImage` | string | 0% |  |
| `reservationAmount` | int/double | 7% |  |
| `salesStatus` | string | 0% | Sold Out |
| `serviceFee` | int/double/null | 8% |  |
| `slug` | string | 100% |  |
| `startingPrice` | int/null | 100% |  |
| `state` | string | 98% |  |
| `tags` | array | 1% |  |
| `tags[]` | string | 1% |  |
| `totalUnits` | int/null | 89% |  |
| `units` | array | 97% |  |
| `units[]` | object | 97% |  |
| `units[]._id` | objectId | 97% |  |
| `units[].availabilityCount` | int | 97% |  |
| `units[].bathrooms` | int/null | 95% |  |
| `units[].bedrooms` | string/null | 85% |  |
| `units[].design` | string | 0% |  |
| `units[].features` | array | 16% |  |
| `units[].features[]` | string | 26% |  |
| `units[].floorPlan` | object | 97% |  |
| `units[].floorPlan.fullImage` | string | 96% |  |
| `units[].floorPlan.link` | string | 1% |  |
| `units[].floorPlan.thumbnail` | string | 3% |  |
| `units[].size` | int/null/double | 96% |  |
| `units[].startingPrice` | int/null/double | 97% |  |
| `units[].subType` | string | 96% |  |
| `units[].unitNo` | string | 2% |  |
| `units[].unitType` | string | 97% |  |
| `updatedAt` | date | 100% | 2026-06-08 .. 2026-10-28 |
| `videoLink` | string | 5% |  |
| `virtualTour` | string | 0% |  |

### developers

74 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `companyType` | string | 40% | Developer, Leasing, Property Management |
| `contactInformation` | object | 100% |  |
| `contactInformation.address` | string | 78% |  |
| `contactInformation.email` | string | 76% |  |
| `contactInformation.phone` | string | 82% |  |
| `contentUpdatedAt` | date | 1% | 2026-12-02 .. 2026-12-02 |
| `createdAt` | date | 100% | 2025-02-20 .. 2026-07-21 |
| `description` | string | 96% |  |
| `developerId` | string | 100% |  |
| `developerType` | string | 78% | Private, Public |
| `documents` | object | 54% |  |
| `documents.marketing` | array | 4% |  |
| `documents.marketing[]` | string | 4% | https://pub-6846200cee304a169b9b0172992a4b9a.r2.dev/uploads/ac861e90-5682-46f5-9, https://pub-6846200cee304a169b9b0172992a4b9a.r2.dev/uploads/0edfca56-b4e4-49b3-9, https://pub-6846200cee304a169b9b0172992a4b9a.r2.dev/uploads/5856de28-6469-4b0f-8 |
| `documents.other` | array | 4% |  |
| `documents.other[]` | string | 4% |  |
| `documents.registration` | array | 4% |  |
| `documents.registration[]` | string | 4% |  |
| `icon` | string | 16% |  |
| `listingVerified` | bool | 1% |  |
| `locations` | array | 1% |  |
| `locations[]` | string | 1% |  |
| `logo` | string | 50% |  |
| `milestones` | array | 0% |  |
| `name` | string | 100% |  |
| `primaryMarkets` | array | 0% |  |
| `slug` | string | 100% |  |
| `socialMediaLinks` | array | 1% |  |
| `socialMediaLinks[]` | string | 1% |  |
| `status` | string | 100% | Active, Inactive |
| `updatedAt` | date | 100% | 2026-10-18 .. 2026-12-02 |
| `users` | array | 0% |  |
| `website` | string | 93% |  |

### buildings

130 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `buildingCategory` | string | 100% | Standard |
| `buildingId` | string | 100% |  |
| `buildingStatus` | string | 100% | Planned |
| `buildingType` | string | 100% | Residential |
| `commonAreas` | array | 0% |  |
| `createdAt` | date | 100% | 2026-04-11 .. 2026-05-23 |
| `name` | string | 100% |  |
| `securityFeatures` | array | 0% |  |
| `updatedAt` | date | 100% | 2026-06-08 .. 2026-06-08 |

### amenities

125 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `amenityId` | string | 100% |  |
| `category` | string | 93% |  |
| `createdAt` | date | 100% | 2025-02-14 .. 2026-07-10 |
| `deletedAt` | date | 6% | 2025-02-14 .. 2025-10-16 |
| `description` | string | 100% |  |
| `icon` | string | 27% |  |
| `name` | string | 100% |  |
| `permaLink` | string | 96% |  |
| `priority` | int | 100% |  |
| `status` | string | 100% | active |
| `type` | string | 100% | feature, amenity |
| `updatedAt` | date | 100% | 2026-07-10 .. 2026-07-10 |

### unitdrafts

5 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `address` | string | 100% |  |
| `amenities` | array | 40% |  |
| `amenities[]` | objectId | 40% |  |
| `areas` | object | 100% |  |
| `areas.builtUpArea` | int | 100% |  |
| `areas.terraceArea` | int | 60% |  |
| `areas.totalArea` | int | 100% |  |
| `areas.unitPlotArea` | int | 60% |  |
| `brochures` | array | 0% |  |
| `city` | string | 80% | Dubai, Abu Dhabi |
| `completionPercentage` | int | 100% |  |
| `country` | string | 100% |  |
| `counts` | object | 100% |  |
| `counts.balcony` | int | 100% |  |
| `counts.bathrooms` | int | 100% |  |
| `counts.bedrooms` | int | 100% |  |
| `counts.carParks` | int | 100% |  |
| `counts.kitchens` | int | 100% |  |
| `counts.livingRooms` | int | 100% |  |
| `counts.maidRooms` | int | 100% |  |
| `counts.parkingSpaces` | int | 100% |  |
| `counts.storeRooms` | int | 100% |  |
| `counts.studyRooms` | int | 100% |  |
| `counts.totalRooms` | int | 100% |  |
| `createdAt` | date | 100% | 2026-01-22 .. 2026-02-26 |
| `createdBy` | objectId | 100% |  |
| `customDeveloperName` | string | 40% |  |
| `customProjectName` | string | 0% |  |
| `description` | string | 100% |  |
| `faqs` | array | 0% |  |
| `floorPlans` | array | 40% |  |
| `floorPlans[]` | string | 40% |  |
| `furnishingStatus` | string | 80% | UnFurnished, Furnished |
| `handoverQuarter` | int | 80% |  |
| `handoverYear` | int | 80% |  |
| `isComplete` | bool | 100% |  |
| `keywords` | array | 0% |  |
| `latitude` | int/double | 60% |  |
| `locality` | string | 40% |  |
| `longitude` | int/double | 60% |  |
| `maintenanceCharges` | int | 60% |  |
| `media` | object | 100% |  |
| `media.brochures` | array | 0% |  |
| `media.documents` | object | 100% |  |
| `media.documents.noc` | array | 0% |  |
| `media.documents.oqood` | array | 40% |  |
| `media.documents.oqood[]` | string | 40% |  |
| `media.documents.other` | array | 0% |  |
| `media.documents.registration` | array | 0% |  |
| `media.documents.soa` | array | 40% |  |
| `media.documents.soa[]` | string | 40% |  |
| `media.documents.spa` | array | 80% |  |
| `media.documents.spa[]` | string | 80% |  |
| `media.emiratesId` | array | 40% |  |
| `media.emiratesId[]` | string | 40% |  |
| `media.floorPlans` | array | 40% |  |
| `media.floorPlans[]` | string | 40% |  |
| `media.images` | array | 40% |  |
| `media.images[]` | string | 40% |  |
| `media.passport` | array | 0% |  |
| `name` | string | 100% |  |
| `originalPrice` | int | 60% |  |
| `paymentPlan` | object | 100% |  |
| `paymentPlan.customDetails` | string | 20% |  |
| `paymentPlan.installmentMilestones` | array | 60% |  |
| `paymentPlan.installmentMilestones[]` | object | 60% |  |
| `paymentPlan.installmentMilestones[]._id` | objectId | 60% |  |
| `paymentPlan.installmentMilestones[].dueDate` | string | 60% |  |
| `paymentPlan.installmentMilestones[].name` | string | 60% |  |
| `paymentPlan.installmentMilestones[].percentage` | int | 60% |  |
| `paymentPlan.installmentSchedule` | string | 40% |  |
| `paymentPlan.paymentType` | string | 100% | Installment |
| `price` | int | 100% |  |
| `priceDetails` | object | 100% |  |
| `priceDetails.additionalCostsPaid` | int | 60% |  |
| `priceDetails.dldFeePercentage` | int | 80% |  |
| `priceDetails.nocPrice` | int | 80% |  |
| `priceDetails.originalPrice` | int | 100% |  |
| `priceDetails.percentagePaid` | int | 80% |  |
| `priceDetails.priceHistory` | array | 0% |  |
| `priceDetails.projected` | array | 0% |  |
| `priceDetails.sellingPrice` | int | 60% |  |
| `priceDetails.serviceCharges` | int | 80% |  |
| `propertyStatus` | string | 60% | Ready, Off Plan |
| `publishStatus` | string | 100% | Draft, Published |
| `purchaserEmiratesIds` | array | 80% |  |
| `purchaserEmiratesIds[]` | string | 80% |  |
| `purchaserPassportNumbers` | array | 40% |  |
| `purchaserPassportNumbers[]` | string | 40% |  |
| `state` | string | 100% |  |
| `status` | string | 100% | Available |
| `totalArea` | string | 60% |  |
| `unitDirection` | string | 40% |  |
| `unitFeatures` | array | 40% |  |
| `unitFeatures[]` | string | 40% |  |
| `unitImages` | array | 40% |  |
| `unitImages[]` | string | 40% |  |
| `unitType` | string | 100% | Apartment, Villa, Townhouse |
| `updatedAt` | date | 100% | 2026-01-22 .. 2026-02-26 |

### listingimportjobs

16 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attempts` | int | 100% |  |
| `columnMapping` | array | 69% |  |
| `columnMapping[]` | object | 69% |  |
| `columnMapping[].key` | string | 69% |  |
| `columnMapping[].value` | string | 69% |  |
| `connectorId` | null | 0% |  |
| `counts` | object | 100% |  |
| `counts.failed` | int | 100% |  |
| `counts.pending` | int | 100% |  |
| `counts.skipped` | int | 100% |  |
| `counts.succeeded` | int | 100% |  |
| `counts.total` | int | 100% |  |
| `counts.warned` | int | 100% |  |
| `createdAt` | date | 100% | 2026-08-12 .. 2026-12-03 |
| `declarationAffirmation` | object/null | 12% |  |
| `declarationAffirmation.affirmedAt` | date | 12% | 2026-11-17 .. 2026-11-17 |
| `declarationAffirmation.affirmedBy` | objectId | 12% |  |
| `declarationAffirmation.hasApprovedBuildingPlan` | bool | 12% |  |
| `declarationAffirmation.hasNocFromDeveloper` | bool | 12% |  |
| `declarationAffirmation.hasOwnershipCertificate` | bool | 12% |  |
| `declarationAffirmation.isVerified` | bool | 12% |  |
| `defaults` | array | 6% |  |
| `defaults[]` | object | 6% |  |
| `defaults[].key` | string | 6% |  |
| `defaults[].value` | string | 6% |  |
| `fileFormat` | string | 69% |  |
| `fileName` | string | 100% |  |
| `finishedAt` | date | 100% | 2026-08-12 .. 2026-12-03 |
| `idempotencyKey` | string/null | 31% |  |
| `lockedAt` | null | 0% |  |
| `lockedBy` | null | 0% |  |
| `options` | object | 100% |  |
| `options.fetchImages` | bool | 100% |  |
| `options.skipDuplicates` | bool | 100% |  |
| `organizationId` | objectId | 100% |  |
| `requestedBy` | objectId | 100% |  |
| `source` | string | 100% | file, api |
| `startedAt` | date | 69% | 2026-08-12 .. 2026-11-17 |
| `status` | string | 100% | completed, completed_with_errors |
| `updatedAt` | date | 100% | 2026-08-12 .. 2026-12-03 |

### listingimportrows

746 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attempts` | int | 100% |  |
| `createdAt` | date | 100% | 2026-08-12 .. 2026-11-17 |
| `error` | string | 6% |  |
| `importJobId` | objectId | 100% |  |
| `mapped` | array | 100% |  |
| `mapped[]` | object | 100% |  |
| `mapped[].key` | string | 100% |  |
| `mapped[].value` | string/int/double/array/bool | 100% |  |
| `mapped[].value[]` | string | 78% |  |
| `mediaFailures` | array | 0% |  |
| `mediaFailures[]` | object | 0% |  |
| `mediaFailures[].reason` | string | 0% |  |
| `mediaFailures[].url` | string | 0% |  |
| `organizationId` | objectId | 100% |  |
| `raw` | array | 100% |  |
| `raw[]` | object | 100% |  |
| `raw[].key` | string | 100% |  |
| `raw[].value` | string/null | 100% |  |
| `rowIndex` | int | 100% |  |
| `status` | string | 100% | succeeded, failed, skipped |
| `targetUnitId` | objectId | 9% |  |
| `unitId` | objectId | 94% |  |
| `updatedAt` | date | 100% | 2026-08-12 .. 2026-11-17 |
| `warnings` | array | 57% |  |
| `warnings[]` | string | 57% |  |

### listingexternalrefs

9 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `connectorId` | objectId | 100% |  |
| `contentHash` | string | 100% |  |
| `createdAt` | date | 100% | 2026-12-03 .. 2026-12-03 |
| `disappearedAt` | date | 11% | 2026-12-03 .. 2026-12-03 |
| `externalId` | string | 100% |  |
| `lastSeenAt` | date | 100% | 2026-12-03 .. 2026-12-03 |
| `organizationId` | objectId | 100% |  |
| `source` | string | 100% | api |
| `status` | string | 100% | active, disappeared |
| `unitId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-12-03 .. 2026-12-03 |


## Location

### locationnodes

421 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `aliases` | array | 49% |  |
| `aliases[]` | string | 49% |  |
| `ancestors` | array | 100% |  |
| `ancestors[]` | objectId | 100% |  |
| `centroid` | null/object | 17% |  |
| `centroid.lat` | double | 17% |  |
| `centroid.lng` | double | 17% |  |
| `createdAt` | date | 100% | 2026-10-12 .. 2026-10-12 |
| `emirateName` | string | 100% |  |
| `emirateSlug` | string | 100% |  |
| `externalIds` | object | 100% |  |
| `externalIds.bayut` | array | 0% |  |
| `externalIds.pf` | array | 0% |  |
| `key` | string | 100% |  |
| `level` | string | 100% | community, subcommunity, emirate, country, city |
| `mergedInto` | null | 0% |  |
| `name` | string | 100% |  |
| `nearby` | array | 14% |  |
| `nearby[]` | objectId | 14% |  |
| `parentId` | null/objectId | 100% |  |
| `redirects` | array | 0% |  |
| `slug` | string | 100% |  |
| `source` | string | 100% | workbook |
| `status` | string | 100% | active |
| `updatedAt` | date | 100% | 2026-10-12 .. 2026-12-09 |
| `urlSegment` | string | 100% |  |

### locationreviewitems

209 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-10-12 .. 2026-12-08 |
| `emirateHint` | string | 100% | Dubai, Abu Dhabi, Sharjah, Ajman, Fujairah, Umm Al Quwain, Ras Al Khaimah |
| `listingCount` | int | 100% |  |
| `raw` | string | 100% |  |
| `rawDisplay` | string | 100% |  |
| `resolvedAt` | null | 0% |  |
| `resolvedBy` | null | 0% |  |
| `resolvedTo` | null | 0% |  |
| `sampleListings` | array | 99% |  |
| `sampleListings[]` | objectId | 99% |  |
| `status` | string | 100% | open |
| `suggestions` | array | 28% |  |
| `suggestions[]` | object | 28% |  |
| `suggestions[].confidence` | double | 28% |  |
| `suggestions[].label` | string | 28% |  |
| `suggestions[].nodeId` | objectId | 28% |  |
| `updatedAt` | date | 100% | 2026-10-12 .. 2026-12-08 |

### countries

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `countryId` | string | 100% |  |
| `createdAt` | date | 100% | 2026-04-27 .. 2026-04-27 |
| `isActive` | bool | 100% |  |
| `isoCode` | string | 100% |  |
| `name` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-06-08 .. 2026-06-08 |

### states

17 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `country` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-04-27 .. 2026-04-27 |
| `isActive` | bool | 100% |  |
| `name` | string | 100% |  |
| `stateId` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-06-08 .. 2026-06-08 |

### nearbyplacescaches

61 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-10-04 .. 2026-12-08 |
| `data` | object | 100% |  |
| `data.entertainment` | array | 100% |  |
| `data.entertainment[]` | object | 100% |  |
| `data.entertainment[].approx` | bool | 100% |  |
| `data.entertainment[].category` | string | 100% | entertainment |
| `data.entertainment[].coordinates` | array | 100% |  |
| `data.entertainment[].coordinates[]` | double | 100% |  |
| `data.entertainment[].distance` | int | 100% |  |
| `data.entertainment[].drivingDistance` | int | 100% |  |
| `data.entertainment[].drivingDuration` | int | 100% |  |
| `data.entertainment[].icon_name` | string | 100% |  |
| `data.entertainment[].name` | string | 100% |  |
| `data.entertainment[].type` | string | 100% | entertainment |
| `data.hotels` | array | 100% |  |
| `data.hotels[]` | object | 100% |  |
| `data.hotels[].approx` | bool | 100% |  |
| `data.hotels[].category` | string | 100% | hotels |
| `data.hotels[].coordinates` | array | 100% |  |
| `data.hotels[].coordinates[]` | double | 100% |  |
| `data.hotels[].distance` | int | 100% |  |
| `data.hotels[].drivingDistance` | int | 100% |  |
| `data.hotels[].drivingDuration` | int | 100% |  |
| `data.hotels[].icon_name` | string | 100% |  |
| `data.hotels[].name` | string | 100% |  |
| `data.hotels[].type` | string | 100% | hotel |
| `data.lastUpdated` | date | 100% | 2026-10-04 .. 2026-12-08 |
| `data.medical` | array | 100% |  |
| `data.medical[]` | object | 100% |  |
| `data.medical[].approx` | bool | 100% |  |
| `data.medical[].category` | string | 100% | medical |
| `data.medical[].coordinates` | array | 100% |  |
| `data.medical[].coordinates[]` | double | 100% |  |
| `data.medical[].distance` | int | 100% |  |
| `data.medical[].drivingDistance` | int | 100% |  |
| `data.medical[].drivingDuration` | int | 100% |  |
| `data.medical[].icon_name` | string | 100% |  |
| `data.medical[].name` | string | 100% |  |
| `data.medical[].type` | string | 100% | pharmacy, hospital |
| `data.mosques` | array | 100% |  |
| `data.mosques[]` | object | 100% |  |
| `data.mosques[].approx` | bool | 100% |  |
| `data.mosques[].category` | string | 100% | mosques |
| `data.mosques[].coordinates` | array | 100% |  |
| `data.mosques[].coordinates[]` | double | 100% |  |
| `data.mosques[].distance` | int | 100% |  |
| `data.mosques[].drivingDistance` | int | 100% |  |
| `data.mosques[].drivingDuration` | int | 100% |  |
| `data.mosques[].icon_name` | string | 100% |  |
| `data.mosques[].name` | string | 100% |  |
| `data.mosques[].type` | string | 100% | mosque |
| `data.parks` | array | 100% |  |
| `data.parks[]` | object | 100% |  |
| `data.parks[].approx` | bool | 100% |  |
| `data.parks[].category` | string | 100% | parks |
| `data.parks[].coordinates` | array | 100% |  |
| `data.parks[].coordinates[]` | double | 100% |  |
| `data.parks[].distance` | int | 100% |  |
| `data.parks[].drivingDistance` | int | 100% |  |
| `data.parks[].drivingDuration` | int | 100% |  |
| `data.parks[].icon_name` | string | 100% |  |
| `data.parks[].name` | string | 100% |  |
| `data.parks[].type` | string | 100% | park |
| `data.petrol` | array | 100% |  |
| `data.petrol[]` | object | 100% |  |
| `data.petrol[].approx` | bool | 100% |  |
| `data.petrol[].category` | string | 100% | petrol |
| `data.petrol[].coordinates` | array | 100% |  |
| `data.petrol[].coordinates[]` | double | 100% |  |
| `data.petrol[].distance` | int | 100% |  |
| `data.petrol[].drivingDistance` | int | 100% |  |
| `data.petrol[].drivingDuration` | int | 100% |  |
| `data.petrol[].icon_name` | string | 100% |  |
| `data.petrol[].name` | string | 100% |  |
| `data.petrol[].type` | string | 100% | gas_station |
| `data.restaurants` | array | 100% |  |
| `data.restaurants[]` | object | 100% |  |
| `data.restaurants[].approx` | bool | 100% |  |
| `data.restaurants[].category` | string | 100% | restaurants |
| `data.restaurants[].coordinates` | array | 100% |  |
| `data.restaurants[].coordinates[]` | double | 100% |  |
| `data.restaurants[].distance` | int | 100% |  |
| `data.restaurants[].drivingDistance` | int | 100% |  |
| `data.restaurants[].drivingDuration` | int | 100% |  |
| `data.restaurants[].icon_name` | string | 100% |  |
| `data.restaurants[].name` | string | 100% |  |
| `data.restaurants[].type` | string | 100% | restaurant, cafe |
| `data.schools` | array | 100% |  |
| `data.schools[]` | object | 100% |  |
| `data.schools[].approx` | bool | 100% |  |
| `data.schools[].category` | string | 100% | schools |
| `data.schools[].coordinates` | array | 100% |  |
| `data.schools[].coordinates[]` | double | 100% |  |
| `data.schools[].distance` | int | 100% |  |
| `data.schools[].drivingDistance` | int | 100% |  |
| `data.schools[].drivingDuration` | int | 100% |  |
| `data.schools[].icon_name` | string | 100% |  |
| `data.schools[].name` | string | 100% |  |
| `data.schools[].type` | string | 100% | school |
| `data.shopping` | array | 100% |  |
| `data.shopping[]` | object | 100% |  |
| `data.shopping[].approx` | bool | 100% |  |
| `data.shopping[].category` | string | 100% | shopping |
| `data.shopping[].coordinates` | array | 100% |  |
| `data.shopping[].coordinates[]` | double | 100% |  |
| `data.shopping[].distance` | int | 100% |  |
| `data.shopping[].drivingDistance` | int | 100% |  |
| `data.shopping[].drivingDuration` | int | 100% |  |
| `data.shopping[].icon_name` | string | 100% |  |
| `data.shopping[].name` | string | 100% |  |
| `data.shopping[].type` | string | 100% | shopping_mall |
| `data.sports` | array | 100% |  |
| `data.sports[]` | object | 100% |  |
| `data.sports[].approx` | bool | 100% |  |
| `data.sports[].category` | string | 100% | sports |
| `data.sports[].coordinates` | array | 100% |  |
| `data.sports[].coordinates[]` | double | 100% |  |
| `data.sports[].distance` | int | 100% |  |
| `data.sports[].drivingDistance` | int | 100% |  |
| `data.sports[].drivingDuration` | int | 100% |  |
| `data.sports[].icon_name` | string | 100% |  |
| `data.sports[].name` | string | 100% |  |
| `data.sports[].type` | string | 100% | fitness_center |
| `data.transport` | array | 97% |  |
| `data.transport[]` | object | 97% |  |
| `data.transport[].approx` | bool | 97% |  |
| `data.transport[].category` | string | 97% | transport |
| `data.transport[].coordinates` | array | 97% |  |
| `data.transport[].coordinates[]` | double | 97% |  |
| `data.transport[].distance` | int | 97% |  |
| `data.transport[].drivingDistance` | int | 97% |  |
| `data.transport[].drivingDuration` | int | 97% |  |
| `data.transport[].icon_name` | string | 97% |  |
| `data.transport[].name` | string | 97% |  |
| `data.transport[].type` | string | 97% | public_transportation_station |
| `failedCategories` | array | 0% |  |
| `key` | string | 100% |  |
| `refillAttempts` | int | 28% |  |


## Portal behaviour

### unitevents

305 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `anonId` | string | 95% |  |
| `channel` | string | 4% | copy, whatsapp, instagram, twitter, facebook |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-12-08 |
| `ip` | string | 100% |  |
| `referrer` | string | 95% |  |
| `source` | string | 100% | web |
| `type` | string | 100% | view, favorite, share, unfavorite |
| `unit` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-06-23 .. 2026-12-08 |
| `user` | null/objectId | 19% |  |
| `userAgent` | string | 100% |  |

### wishlists

96 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2025-03-30 .. 2026-09-25 |
| `projects` | array | 14% |  |
| `projects[]` | objectId | 14% |  |
| `rentals` | array | 5% |  |
| `rentals[]` | objectId | 5% |  |
| `units` | array | 6% |  |
| `units[]` | objectId | 6% |  |
| `updatedAt` | date | 100% | 2025-03-30 .. 2026-09-25 |
| `user` | objectId | 100% |  |

### suggestlogs

64 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `clickedPath` | null/string | 5% |  |
| `createdAt` | date | 100% | 2026-10-12 .. 2026-12-03 |
| `purpose` | string/null | 75% | buy, projects, None |
| `q` | string | 100% |  |
| `resultCount` | int/null | 95% |  |

### savedsearches

0 documents.

_Empty collection._

### listingappearanceevents

4264 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-22 .. 2026-10-12 |
| `dedupeKey` | string | 100% |  |
| `expiresAt` | date | 100% | 2026-12-21 .. 2027-01-10 |
| `observationKey` | string | 100% |  |
| `observedAt` | date | 100% | 2026-09-22 .. 2026-10-12 |
| `organizationId` | objectId | 100% |  |
| `position` | int | 100% |  |
| `queryGroup` | string | 100% |  |
| `rankingMode` | string | 100% | enabled |
| `rankingVersion` | string | 100% |  |
| `source` | string | 100% | server |
| `surface` | string | 100% | buy, rent |
| `unitId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-09-22 .. 2026-10-12 |

### listingappearanceobservations

544 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-22 .. 2026-12-08 |
| `eligibleOrganizationIds` | array | 100% |  |
| `eligibleOrganizationIds[]` | objectId | 100% |  |
| `eligibleUnitCount` | int | 100% |  |
| `expiresAt` | date | 100% | 2026-12-21 .. 2027-03-08 |
| `observationKey` | string | 100% |  |
| `observedAt` | date | 100% | 2026-09-22 .. 2026-12-08 |
| `queryGroup` | string | 100% |  |
| `rankingMode` | string | 100% | enabled |
| `rankingVersion` | string | 100% |  |
| `source` | string | 100% | server |
| `surface` | string | 100% | buy, rent |
| `updatedAt` | date | 100% | 2026-09-22 .. 2026-12-08 |

### listingfairnesstelemetries

363 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `configVersion` | int | 100% |  |
| `conflict` | string | 39% |  |
| `createdAt` | date | 100% | 2026-11-14 .. 2026-12-08 |
| `durationMs` | int | 100% |  |
| `expiresAt` | date | 100% | 2026-12-14 .. 2027-01-07 |
| `fetchedCandidates` | int | 100% |  |
| `mode` | string | 100% | enabled |
| `overlapCount` | int | 100% |  |
| `positionMatchCount` | int | 100% |  |
| `rankedIds` | array | 96% |  |
| `rankedIds[]` | string | 96% |  |
| `refillCount` | int | 100% |  |
| `requestedPage` | int | 100% |  |
| `resultMode` | string | 100% | list |
| `servedIds` | array | 96% |  |
| `servedIds[]` | string | 96% |  |
| `sessionId` | string | 100% |  |
| `signatureHash` | string | 100% |  |
| `sourceBatches` | int | 100% |  |
| `surface` | string | 100% | off-plan, buy, rent |
| `updatedAt` | date | 100% | 2026-11-14 .. 2026-12-08 |

### chatmessages

266 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-02-17 .. 2026-09-23 |
| `message` | string | 100% |  |
| `messageType` | string | 100% |  |
| `timestamp` | date | 100% | 2026-02-17 .. 2026-09-23 |
| `updatedAt` | date | 100% | 2026-02-17 .. 2026-09-23 |
| `user` | objectId | 100% |  |

### savedblogs

9 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `blog` | array | 100% |  |
| `blog[]` | objectId | 100% |  |
| `createdAt` | date | 100% | 2025-08-01 .. 2026-08-11 |
| `updatedAt` | date | 100% | 2025-08-01 .. 2026-08-11 |
| `user` | objectId | 100% |  |

### landingpages

40 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `count` | int | 100% |  |
| `countHistory` | array | 100% |  |
| `countHistory[]` | object | 100% |  |
| `countHistory[].d` | string | 100% |  |
| `countHistory[].n` | int | 100% |  |
| `createdAt` | date | 100% | 2026-10-12 .. 2026-11-21 |
| `dataBlock` | object/null | 22% |  |
| `dataBlock.answer` | string | 22% |  |
| `dataBlock.asOf` | string | 22% |  |
| `dataBlock.byBeds` | array | 22% |  |
| `dataBlock.byBeds[]` | object | 22% |  |
| `dataBlock.byBeds[].beds` | int | 22% |  |
| `dataBlock.byBeds[].count` | int | 22% |  |
| `dataBlock.byBeds[].median` | int | 22% |  |
| `dataBlock.dld` | null | 0% |  |
| `dataBlock.forward` | null | 0% |  |
| `dataBlock.listingCount` | int | 22% |  |
| `dataBlock.period` | string | 22% | total, year |
| `dataBlock.range` | null/object | 12% |  |
| `dataBlock.range.p5` | int | 12% |  |
| `dataBlock.range.p95` | int | 12% |  |
| `dataBlock.sourceLine` | string | 22% | Asking prices from live listings on TruEstates.ai. |
| `dataBlock.yield` | object/null | 15% |  |
| `dataBlock.yield.beds` | null | 0% |  |
| `dataBlock.yield.pct` | double | 15% |  |
| `extra` | null/object | 57% |  |
| `extra.kind` | string | 57% | ready, beds, furnished |
| `extra.value` | string | 57% |  |
| `filters` | object | 100% |  |
| `filters.bedrooms` | int | 25% |  |
| `filters.furnishing` | string | 5% | Furnished |
| `filters.location` | string | 95% |  |
| `filters.purpose` | string | 100% | buy, rent |
| `filters.status` | string | 28% | ready |
| `filters.unitType` | array | 57% |  |
| `filters.unitType[]` | string | 57% | Apartment, Villa |
| `forceHidden` | bool | 100% |  |
| `guide` | object | 100% |  |
| `guide.approvedAt` | null | 0% |  |
| `guide.approvedBy` | null | 0% |  |
| `guide.draft` | string | 0% |  |
| `guide.draftedAt` | null | 0% |  |
| `guide.published` | string | 0% |  |
| `guideEligible` | bool | 100% |  |
| `h1` | string | 100% |  |
| `lastmod` | date | 100% | 2026-10-12 .. 2026-12-09 |
| `level` | string | 100% | community, emirate, country |
| `links` | object | 100% |  |
| `links.children` | array | 5% |  |
| `links.children[]` | object | 5% |  |
| `links.children[].count` | int | 5% |  |
| `links.children[].label` | string | 5% |  |
| `links.children[].path` | string | 5% |  |
| `links.nearby` | array | 0% |  |
| `links.newProjects` | array | 22% |  |
| `links.newProjects[]` | object | 22% |  |
| `links.newProjects[].count` | int | 22% |  |
| `links.newProjects[].label` | string | 22% |  |
| `links.newProjects[].path` | string | 22% |  |
| `links.otherPurpose` | array | 18% |  |
| `links.otherPurpose[]` | object | 18% |  |
| `links.otherPurpose[].count` | int | 18% |  |
| `links.otherPurpose[].label` | string | 18% |  |
| `links.otherPurpose[].path` | string | 18% |  |
| `links.popular` | array | 15% |  |
| `links.popular[]` | object | 15% |  |
| `links.popular[].count` | int | 15% |  |
| `links.popular[].label` | string | 15% |  |
| `links.popular[].path` | string | 15% |  |
| `links.sameElsewhere` | array | 0% |  |
| `liveSince` | date/null | 22% | 2026-10-12 .. 2026-11-02 |
| `locationId` | null/objectId | 95% |  |
| `locationPath` | array | 95% |  |
| `locationPath[]` | objectId | 95% |  |
| `metaDescription` | string | 100% |  |
| `parentPath` | null/string | 95% |  |
| `path` | string | 100% |  |
| `purpose` | string | 100% | buy, rent |
| `seo` | object | 62% |  |
| `seo.lockTitle` | bool | 12% |  |
| `seo.metaDescription` | string | 0% |  |
| `seo.title` | string | 0% |  |
| `stats` | object | 100% |  |
| `stats.byBeds` | object | 100% |  |
| `stats.byBeds.0` | object | 32% |  |
| `stats.byBeds.1` | object | 45% |  |
| `stats.byBeds.2` | object | 52% |  |
| `stats.byBeds.3` | object | 18% |  |
| `stats.byBeds.4` | object | 22% |  |
| `stats.byBeds.5` | object | 15% |  |
| `stats.children` | array | 48% |  |
| `stats.children[]` | object | 48% |  |
| `stats.children[].count` | int | 48% |  |
| `stats.children[].name` | string | 48% |  |
| `stats.children[].path` | string | 48% |  |
| `stats.computedAt` | string | 100% |  |
| `stats.count` | int | 100% |  |
| `stats.currency` | string | 100% | AED |
| `stats.max` | int | 100% |  |
| `stats.median` | int | 100% |  |
| `stats.min` | int | 100% |  |
| `stats.p5` | int | 100% |  |
| `stats.p95` | int | 100% |  |
| `stats.period` | string | 100% | total, year |
| `status` | string | 100% | waiting, live |
| `statusSince` | date | 100% | 2026-10-12 .. 2026-11-21 |
| `title` | string | 100% |  |
| `type` | string | 100% | apartments, properties, villas |
| `updatedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `urlSegment` | null/string | 95% |  |
| `wave` | int | 100% |  |


## In-house intelligence (cached outputs)

### priceforecasts

818 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `bedroom` | int | 100% |  |
| `date` | date | 100% | 2019-01-31 .. 2027-06-30 |
| `location` | string | 100% |  |
| `price` | double | 100% |  |

### areatrends

194 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `area_name` | string | 100% |  |
| `instance_date` | date | 100% | 2022-01-31 .. 2025-03-31 |
| `rooms` | string | 100% |  |
| `smoothed_price` | double | 100% |  |

### marketinsightsnapshots

659 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `asOfDate` | date | 100% | 2025-04-01 .. 2026-12-09 |
| `createdAt` | date | 100% | 2026-04-17 .. 2026-12-08 |
| `domain` | string | 100% |  |
| `payload` | object | 100% |  |
| `payload.ageDistribution` | array | 0% |  |
| `payload.ageDistribution[]` | object | 0% |  |
| `payload.ageDistribution[].color` | string | 0% |  |
| `payload.ageDistribution[].label` | string | 0% |  |
| `payload.ageDistribution[].meta` | string | 0% |  |
| `payload.ageDistribution[].value` | int | 0% |  |
| `payload.asOfDate` | string | 4% |  |
| `payload.assetSnapshots` | null/array | 2% |  |
| `payload.assetSnapshots[]` | object | 2% |  |
| `payload.assetSnapshots[].category` | string | 2% | Commodity, Digital Asset |
| `payload.assetSnapshots[].change1d` | double | 2% |  |
| `payload.assetSnapshots[].change1y` | double | 2% |  |
| `payload.assetSnapshots[].change30d` | double | 2% |  |
| `payload.assetSnapshots[].currency` | string | 2% | USD |
| `payload.assetSnapshots[].currentPrice` | int/double | 2% |  |
| `payload.assetSnapshots[].id` | string | 2% |  |
| `payload.assetSnapshots[].name` | string | 2% |  |
| `payload.assetSnapshots[].series` | array | 2% |  |
| `payload.assetSnapshots[].series[]` | object | 2% |  |
| `payload.assetSnapshots[].updatedAt` | string | 2% |  |
| `payload.assetSource` | null/string | 2% | None, live |
| `payload.baseRate` | double | 0% |  |
| `payload.cacheKey` | string | 95% |  |
| `payload.category` | string | 1% | Commodity, Digital Asset |
| `payload.change1d` | double | 1% |  |
| `payload.change1y` | double | 1% |  |
| `payload.change30d` | double | 1% |  |
| `payload.currency` | string | 1% | USD |
| `payload.currentPrice` | double | 1% |  |
| `payload.dataSource` | string | 0% | FCSC UAE in Figures 2023 (static baseline) |
| `payload.date` | string | 0% |  |
| `payload.distribution` | array | 1% |  |
| `payload.distribution[]` | object | 1% |  |
| `payload.distribution[].description` | string | 1% |  |
| `payload.distribution[].id` | string | 1% |  |
| `payload.distribution[].items` | array | 1% |  |
| `payload.distribution[].items[]` | object | 1% |  |
| `payload.distribution[].span` | string | 1% |  |
| `payload.distribution[].title` | string | 1% |  |
| `payload.distribution[].type` | string | 1% | distribution |
| `payload.eibor3M` | double | 0% |  |
| `payload.expatShare` | object | 0% |  |
| `payload.expatShare.value` | int | 0% |  |
| `payload.expatShare.year` | int | 0% |  |
| `payload.fetchedAt` | string | 0% |  |
| `payload.gdpGrowth` | object | 0% |  |
| `payload.gdpGrowth.value` | double | 0% |  |
| `payload.gdpGrowth.year` | int | 0% |  |
| `payload.gdpSeries` | array | 0% |  |
| `payload.gdpSeries[]` | object | 0% |  |
| `payload.gdpSeries[].value` | double | 0% |  |
| `payload.gdpSeries[].year` | string | 0% |  |
| `payload.gdpUsd` | object | 0% |  |
| `payload.gdpUsd.value` | double | 0% |  |
| `payload.gdpUsd.year` | int | 0% |  |
| `payload.headlines` | array | 0% |  |
| `payload.headlines[]` | object | 0% |  |
| `payload.headlines[].publishedAt` | string | 0% |  |
| `payload.headlines[].source` | string | 0% | Al Jazeera |
| `payload.headlines[].title` | string | 0% |  |
| `payload.id` | string | 1% |  |
| `payload.inflation` | object | 0% |  |
| `payload.inflation.value` | double | 0% |  |
| `payload.inflation.year` | int | 0% |  |
| `payload.inflationSeries` | array | 0% |  |
| `payload.inflationSeries[]` | object | 0% |  |
| `payload.inflationSeries[].value` | double | 0% |  |
| `payload.inflationSeries[].year` | string | 0% |  |
| `payload.kpis` | array | 3% |  |
| `payload.kpis[]` | object | 3% |  |
| `payload.kpis[].change` | string | 2% |  |
| `payload.kpis[].detail` | string | 3% |  |
| `payload.kpis[].label` | string | 3% |  |
| `payload.kpis[].tone` | string | 3% |  |
| `payload.kpis[].value` | string | 3% |  |
| `payload.laborForceParticipation` | object | 0% |  |
| `payload.laborForceParticipation.value` | double | 0% |  |
| `payload.laborForceParticipation.year` | int | 0% |  |
| `payload.mapOverlays` | array | 2% |  |
| `payload.mapOverlays[]` | object | 2% |  |
| `payload.mapOverlays[].cells` | array | 2% |  |
| `payload.mapOverlays[].cells[]` | object | 2% |  |
| `payload.mapOverlays[].description` | string | 2% |  |
| `payload.mapOverlays[].id` | string | 2% |  |
| `payload.mapOverlays[].span` | string | 2% |  |
| `payload.mapOverlays[].title` | string | 2% |  |
| `payload.mapOverlays[].type` | string | 2% | heatmap |
| `payload.mortgageRateEstimate` | double | 0% |  |
| `payload.name` | string | 1% |  |
| `payload.narrative` | object | 4% |  |
| `payload.narrative.body` | string | 4% |  |
| `payload.narrative.title` | string | 4% |  |
| `payload.narrative.tone` | string | 4% |  |
| `payload.population` | object | 0% |  |
| `payload.population.value` | int | 0% |  |
| `payload.population.year` | int | 0% |  |
| `payload.populationGrowth` | object | 0% |  |
| `payload.populationGrowth.value` | double | 0% |  |
| `payload.populationGrowth.year` | int | 0% |  |
| `payload.rankings` | array | 3% |  |
| `payload.rankings[]` | object | 3% |  |
| `payload.rankings[].description` | string | 3% |  |
| `payload.rankings[].id` | string | 3% |  |
| `payload.rankings[].rows` | array | 3% |  |
| `payload.rankings[].rows[]` | object | 3% |  |
| `payload.rankings[].span` | string | 3% |  |
| `payload.rankings[].title` | string | 3% |  |
| `payload.rankings[].type` | string | 3% | ranking |
| `payload.series` | array | 2% |  |
| `payload.series[]` | object | 2% |  |
| `payload.series[].description` | string | 1% |  |
| `payload.series[].id` | string | 1% |  |
| `payload.series[].series` | object | 1% |  |
| `payload.series[].span` | string | 1% |  |
| `payload.series[].timestamp` | string | 1% |  |
| `payload.series[].title` | string | 1% |  |
| `payload.series[].type` | string | 1% | series |
| `payload.series[].value` | double | 1% |  |
| `payload.source` | string | 0% | CBUAE Historical Approximation |
| `payload.sourceCountries` | array | 0% |  |
| `payload.sourceCountries[]` | object | 0% |  |
| `payload.sourceCountries[].label` | string | 0% |  |
| `payload.sourceCountries[].meta` | string | 0% |  |
| `payload.sourceCountries[].value` | string | 0% |  |
| `payload.sourceMeta` | array | 4% |  |
| `payload.sourceMeta[]` | object | 4% |  |
| `payload.sourceMeta[].category` | string | 4% | market, fallback, internal, ai, official, news |
| `payload.sourceMeta[].details` | string | 4% |  |
| `payload.sourceMeta[].mode` | string | 4% | live, fallback |
| `payload.sourceMeta[].name` | string | 4% |  |
| `payload.sourceMeta[].stale` | bool | 2% |  |
| `payload.sourceMeta[].updatedAt` | string | 4% |  |
| `payload.spotlight` | null/object | 1% |  |
| `payload.spotlight.body` | string | 1% |  |
| `payload.spotlight.title` | string | 1% |  |
| `payload.spotlight.tone` | string | 1% |  |
| `payload.summary` | object | 4% |  |
| `payload.summary.description` | string | 4% |  |
| `payload.summary.scopeLabel` | string | 4% |  |
| `payload.summary.title` | string | 4% |  |
| `payload.summaryRail` | null/array | 1% |  |
| `payload.summaryRail[]` | object | 1% |  |
| `payload.summaryRail[].change` | string | 1% |  |
| `payload.summaryRail[].detail` | string | 1% |  |
| `payload.summaryRail[].label` | string | 1% |  |
| `payload.summaryRail[].tone` | string | 1% |  |
| `payload.summaryRail[].value` | string | 1% |  |
| `payload.tab` | object | 4% |  |
| `payload.tab.description` | string | 3% |  |
| `payload.tab.key` | string | 4% |  |
| `payload.tab.modules` | array | 3% |  |
| `payload.tab.modules[]` | object | 3% |  |
| `payload.tab.narrative` | object | 3% |  |
| `payload.tab.summaryKpis` | array | 3% |  |
| `payload.tab.summaryKpis[]` | object | 3% |  |
| `payload.tab.title` | string | 3% |  |
| `payload.unemployment` | object | 0% |  |
| `payload.unemployment.value` | double | 0% |  |
| `payload.unemployment.year` | int | 0% |  |
| `payload.updatedAt` | string | 4% |  |
| `payload.value` | object/array | 95% |  |
| `payload.value.adjustedChange` | double | 6% |  |
| `payload.value.areas` | array | 25% |  |
| `payload.value.areas[]` | object | 25% |  |
| `payload.value.before_prediction` | array | 6% |  |
| `payload.value.before_prediction[]` | object | 6% |  |
| `payload.value.change` | double | 8% |  |
| `payload.value.covered` | bool | 0% |  |
| `payload.value.datasetEnd` | string | 25% |  |
| `payload.value.distributions` | object | 25% |  |
| `payload.value.emirate` | string | 0% | uae |
| `payload.value.features` | array | 1% |  |
| `payload.value.features[]` | object | 1% |  |
| `payload.value.floorBands` | array | 1% |  |
| `payload.value.floorBands[]` | object | 1% |  |
| `payload.value.forecast` | array | 6% |  |
| `payload.value.forecastData` | object | 5% |  |
| `payload.value.forecast[]` | object | 6% |  |
| `payload.value.headlines` | array | 5% |  |
| `payload.value.headlines[]` | object | 5% |  |
| `payload.value.history` | array | 25% |  |
| `payload.value.history[]` | object | 25% |  |
| `payload.value.horizonEnd` | string | 8% |  |
| `payload.value.horizonLabel` | string | 8% |  |
| `payload.value.lastRecorded` | string | 8% |  |
| `payload.value.latest` | object | 25% |  |
| `payload.value.medianAnnualRent` | object | 37% |  |
| `payload.value.medianRateSqm` | object | 37% |  |
| `payload.value.medianSalePrice` | object | 37% |  |
| `payload.value.narrative` | string | 6% |  |
| `payload.value.news_adjusted_forecast` | array | 6% |  |
| `payload.value.news_adjusted_forecast[]` | object | 6% |  |
| `payload.value.news_available` | bool | 6% |  |
| `payload.value.page` | int | 7% |  |
| `payload.value.pageSize` | int | 7% |  |
| `payload.value.partialPeriod` | string/null | 24% |  |
| `payload.value.pastYearChange` | double | 8% |  |
| `payload.value.periodPresets` | array | 0% |  |
| `payload.value.periodPresets[]` | object | 0% |  |
| `payload.value.prediction_point` | array | 6% |  |
| `payload.value.prediction_point[]` | object | 6% |  |
| `payload.value.propertyTypes` | array | 0% |  |
| `payload.value.propertyTypes[]` | object | 0% |  |
| `payload.value.regTypes` | array | 0% |  |
| `payload.value.regTypes[]` | object | 0% |  |
| `payload.value.rows` | array | 10% |  |
| `payload.value.rows[]` | object | 10% |  |
| `payload.value.scannedFrom` | string/null | 3% |  |
| `payload.value.scannedTo` | string/null | 3% |  |
| `payload.value.scatterCount` | int | 1% |  |
| `payload.value.series` | object | 8% |  |
| `payload.value.sizeCurve` | array | 1% |  |
| `payload.value.sizeCurve[]` | object | 1% |  |
| `payload.value.sourcedEmirates` | array | 0% |  |
| `payload.value.sourcedEmirates[]` | string | 0% |  |
| `payload.value.totalRecords` | int | 7% |  |
| `payload.value.totalValueAed` | object | 37% |  |
| `payload.value.transactionTypes` | array | 0% |  |
| `payload.value.transactionTypes[]` | object | 0% |  |
| `payload.value.truncated` | bool | 4% |  |
| `payload.value.unitTypes` | array | 0% |  |
| `payload.value.unitTypes[]` | object | 0% |  |
| `payload.value.volume` | object | 37% |  |
| `payload.value[]` | object | 2% |  |
| `payload.value[].key` | string | 2% |  |
| `payload.value[].label` | string | 2% |  |
| `payload.value[].value` | int | 2% |  |
| `refreshedAt` | date | 100% | 2026-05-08 .. 2026-12-09 |
| `scopeId` | string | 100% |  |
| `scopeType` | string | 100% | emirate, area, property, country, world |
| `sourceMeta` | array | 99% |  |
| `sourceMeta[]` | object | 99% |  |
| `sourceMeta[].asOfDate` | null/string | 42% |  |
| `sourceMeta[].category` | string | 99% | market, fallback, internal, official, ai, news |
| `sourceMeta[].details` | string | 4% |  |
| `sourceMeta[].mode` | string | 99% | live, fallback |
| `sourceMeta[].name` | string | 99% |  |
| `sourceMeta[].stale` | bool | 2% |  |
| `sourceMeta[].updatedAt` | string | 4% |  |
| `stale` | bool | 100% |  |
| `timeframe` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-05-08 .. 2026-12-09 |

### marketinsightrefreshstatuses

9 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `cadenceMinutes` | int | 100% |  |
| `category` | string | 100% | official, derived, news, ai |
| `configured` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-04-17 .. 2026-04-27 |
| `details` | string | 100% |  |
| `lastAttemptAt` | date | 100% | 2026-05-08 .. 2026-12-09 |
| `lastError` | string/null | 89% |  |
| `lastSuccessAt` | null/date | 11% | 2026-12-09 .. 2026-12-09 |
| `nextScheduledAt` | date | 100% | 2026-05-08 .. 2026-12-09 |
| `sourceKey` | string | 100% |  |
| `sourceName` | string | 100% |  |
| `stale` | bool | 100% |  |
| `updatedAt` | date | 100% | 2026-05-08 .. 2026-12-09 |

### agencyareasnapshots

340 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `agencies` | int | 100% |  |
| `city` | string | 91% | Dubai, Abu Dhabi, Sharjah, Ajman, Emirate of Ras Al Khaimah |
| `computedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `emirate` | string | 82% | Dubai, Abu Dhabi, Sharjah, Ajman, Emirate of Ras Al Khaimah, Ras Al Khaimah |
| `key` | string | 100% |  |
| `leads` | int | 100% |  |
| `listings` | int | 100% |  |
| `live` | int | 100% |  |
| `name` | string | 100% |  |
| `offersReceived` | int | 100% |  |
| `range` | string | 100% |  |
| `rent` | int | 100% |  |
| `rentalInterests` | int | 100% |  |
| `resaleOffers` | int | 100% |  |
| `sale` | int | 100% |  |
| `views` | int | 100% |  |

### agencyinventorysnapshots

39 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `activity` | object | 100% |  |
| `activity.30d` | object | 100% |  |
| `activity.30d.callTaps` | int | 100% |  |
| `activity.30d.contactTaps` | int | 100% |  |
| `activity.30d.leadsConverted` | int | 100% |  |
| `activity.30d.leadsReceived` | int | 100% |  |
| `activity.30d.leadsUnassigned` | int | 100% |  |
| `activity.30d.listingViews` | int | 100% |  |
| `activity.30d.offersReceived` | int | 100% |  |
| `activity.30d.rentContactTaps` | int | 100% |  |
| `activity.30d.rentalInterests` | int | 100% |  |
| `activity.30d.resaleOffers` | int | 100% |  |
| `activity.30d.saleContactTaps` | int | 100% |  |
| `activity.30d.since` | date | 100% | 2026-11-09 .. 2026-11-09 |
| `activity.30d.tapLeads` | int | 100% |  |
| `activity.30d.whatsappTaps` | int | 100% |  |
| `activity.365d` | object | 100% |  |
| `activity.365d.callTaps` | int | 100% |  |
| `activity.365d.contactTaps` | int | 100% |  |
| `activity.365d.leadsConverted` | int | 100% |  |
| `activity.365d.leadsReceived` | int | 100% |  |
| `activity.365d.leadsUnassigned` | int | 100% |  |
| `activity.365d.listingViews` | int | 100% |  |
| `activity.365d.offersReceived` | int | 100% |  |
| `activity.365d.rentContactTaps` | int | 100% |  |
| `activity.365d.rentalInterests` | int | 100% |  |
| `activity.365d.resaleOffers` | int | 100% |  |
| `activity.365d.saleContactTaps` | int | 100% |  |
| `activity.365d.since` | date | 100% | 2025-12-09 .. 2025-12-09 |
| `activity.365d.tapLeads` | int | 100% |  |
| `activity.365d.whatsappTaps` | int | 100% |  |
| `activity.7d` | object | 100% |  |
| `activity.7d.callTaps` | int | 100% |  |
| `activity.7d.contactTaps` | int | 100% |  |
| `activity.7d.leadsConverted` | int | 100% |  |
| `activity.7d.leadsReceived` | int | 100% |  |
| `activity.7d.leadsUnassigned` | int | 100% |  |
| `activity.7d.listingViews` | int | 100% |  |
| `activity.7d.offersReceived` | int | 100% |  |
| `activity.7d.rentContactTaps` | int | 100% |  |
| `activity.7d.rentalInterests` | int | 100% |  |
| `activity.7d.resaleOffers` | int | 100% |  |
| `activity.7d.saleContactTaps` | int | 100% |  |
| `activity.7d.since` | date | 100% | 2026-12-02 .. 2026-12-02 |
| `activity.7d.tapLeads` | int | 100% |  |
| `activity.7d.whatsappTaps` | int | 100% |  |
| `activity.90d` | object | 100% |  |
| `activity.90d.callTaps` | int | 100% |  |
| `activity.90d.contactTaps` | int | 100% |  |
| `activity.90d.leadsConverted` | int | 100% |  |
| `activity.90d.leadsReceived` | int | 100% |  |
| `activity.90d.leadsUnassigned` | int | 100% |  |
| `activity.90d.listingViews` | int | 100% |  |
| `activity.90d.offersReceived` | int | 100% |  |
| `activity.90d.rentContactTaps` | int | 100% |  |
| `activity.90d.rentalInterests` | int | 100% |  |
| `activity.90d.resaleOffers` | int | 100% |  |
| `activity.90d.saleContactTaps` | int | 100% |  |
| `activity.90d.since` | date | 100% | 2026-09-10 .. 2026-09-10 |
| `activity.90d.tapLeads` | int | 100% |  |
| `activity.90d.whatsappTaps` | int | 100% |  |
| `activity.all` | object | 100% |  |
| `activity.all.callTaps` | int | 100% |  |
| `activity.all.contactTaps` | int | 100% |  |
| `activity.all.leadsConverted` | int | 100% |  |
| `activity.all.leadsReceived` | int | 100% |  |
| `activity.all.leadsUnassigned` | int | 100% |  |
| `activity.all.listingViews` | int | 100% |  |
| `activity.all.offersReceived` | int | 100% |  |
| `activity.all.rentContactTaps` | int | 100% |  |
| `activity.all.rentalInterests` | int | 100% |  |
| `activity.all.resaleOffers` | int | 100% |  |
| `activity.all.saleContactTaps` | int | 100% |  |
| `activity.all.tapLeads` | int | 100% |  |
| `activity.all.whatsappTaps` | int | 100% |  |
| `appearanceCount` | int | 100% |  |
| `createdAt` | date | 100% | 2026-09-18 .. 2026-11-22 |
| `eligibleObservations` | int | 100% |  |
| `lastComputedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `latestSubstantiveUpdateAt` | date | 13% | 2026-07-22 .. 2026-12-08 |
| `liveRentalUnits` | int | 100% |  |
| `liveSaleUnits` | int | 100% |  |
| `liveUnits` | int | 100% |  |
| `observationWindowEnd` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `observationWindowStart` | date | 100% | 2026-12-02 .. 2026-12-02 |
| `onboardingAt` | date | 100% | 2026-06-23 .. 2026-11-22 |
| `organizationId` | objectId | 100% |  |
| `totalUnits` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `verifiedCompleteRentalUnits` | int | 100% |  |
| `verifiedCompleteSaleUnits` | int | 100% |  |
| `verifiedCompleteUnits` | int | 100% |  |
| `visibilityCategory` | string | 100% | Insufficient data, High |
| `visibilityPercent` | int | 13% |  |
| `zeroLiveUnitAt` | date | 87% | 2026-07-20 .. 2026-12-06 |
| `zeroLiveUnitDueAt` | date | 100% | 2026-07-07 .. 2026-12-06 |
| `zeroLiveUnitFlag` | bool | 100% |  |


## Marketing

### campaigns

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `audienceId` | objectId | 100% |  |
| `channel` | string | 100% | email |
| `createdAt` | date | 100% | 2026-11-21 .. 2026-11-21 |
| `createdBy` | objectId | 100% |  |
| `emailTemplateId` | objectId | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `senderUserId` | objectId | 100% |  |
| `status` | string | 100% | draft |
| `updatedAt` | date | 100% | 2026-12-04 .. 2026-12-04 |
| `updatedBy` | objectId | 100% |  |

### audiences

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-11-21 .. 2026-11-21 |
| `createdBy` | objectId | 100% |  |
| `description` | string | 100% |  |
| `filter` | object | 100% |  |
| `filter.children` | array | 100% |  |
| `filter.children[]` | object | 100% |  |
| `filter.children[].field` | string | 100% |  |
| `filter.children[].operator` | string | 100% |  |
| `filter.children[].value` | string | 100% |  |
| `filter.junctions` | array | 0% |  |
| `name` | string | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-11-21 .. 2026-11-21 |
| `updatedBy` | objectId | 100% |  |

### advertisements

0 documents.

_Empty collection._

### marketingconnectorconfigs

0 documents.

_Empty collection._

### emailtemplates

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attachments` | array | 0% |  |
| `clonedFromId` | null | 0% |  |
| `createdAt` | date | 100% | 2026-09-28 .. 2026-09-28 |
| `createdBy` | objectId | 100% |  |
| `developerName` | string | 100% |  |
| `documentAttachments` | array | 0% |  |
| `folderId` | null | 0% |  |
| `htmlBody` | string | 100% |  |
| `language` | string | 100% |  |
| `lastModifiedBy` | objectId | 100% |  |
| `lockLevel` | string | 100% | none |
| `messageCategory` | string | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `published` | object | 100% |  |
| `published.attachments` | array | 0% |  |
| `published.documentAttachments` | array | 0% |  |
| `published.htmlBody` | string | 100% |  |
| `published.publishedAt` | date | 100% | 2026-09-28 .. 2026-09-28 |
| `published.publishedBy` | objectId | 100% |  |
| `published.subject` | string | 100% |  |
| `published.version` | int | 100% |  |
| `recipientObjectTypes` | array | 0% |  |
| `requiredFields` | array | 0% |  |
| `status` | string | 100% | active |
| `subject` | string | 100% |  |
| `supportedObjects` | array | 100% |  |
| `supportedObjects[]` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-09-28 .. 2026-09-28 |
| `version` | int | 100% |  |
| `versions` | array | 0% |  |

### outboundmessages

22 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `activityId` | objectId | 91% |  |
| `actorUserId` | objectId | 32% |  |
| `appointmentId` | objectId | 68% |  |
| `attachments` | array | 73% |  |
| `attachments[]` | object | 73% |  |
| `attachments[].filename` | string | 73% |  |
| `attachments[].size` | int | 73% |  |
| `attachments[].source` | string | 73% | system |
| `audience` | string | 100% |  |
| `bcc` | array | 0% |  |
| `bodyHash` | string | 100% |  |
| `category` | string | 100% | transactional, marketing |
| `cc` | array | 0% |  |
| `channel` | string | 100% | email |
| `createdAt` | date | 100% | 2026-09-28 .. 2026-12-08 |
| `deliveryStatus` | string | 41% | delivered, bounced, soft_bounced |
| `edited` | bool | 100% |  |
| `fromAddress` | string | 100% |  |
| `fromName` | string | 100% |  |
| `html` | string | 100% |  |
| `mode` | string | 100% | automated, manual |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `providerMessageId` | string | 96% |  |
| `recordId` | objectId | 100% |  |
| `replyTo` | string | 100% |  |
| `resolvedValues` | object | 9% |  |
| `resolvedValues.Lead›fullName` | string | 9% |  |
| `senderUserId` | objectId | 100% |  |
| `sentAt` | date | 96% | 2026-09-28 .. 2026-12-08 |
| `status` | string | 100% | sent, bounced, queued |
| `subject` | string | 100% |  |
| `subjectObjectKey` | string | 4% |  |
| `subjectRecordId` | objectId | 4% |  |
| `templateId` | objectId | 18% |  |
| `templateName` | string | 23% |  |
| `templateVersion` | int | 18% |  |
| `text` | string | 100% |  |
| `to` | array | 100% |  |
| `to[]` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-09-28 .. 2026-12-08 |
| `valuesHash` | string | 100% |  |

### messageevents

36 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `at` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `channel` | string | 100% | email |
| `createdAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `dedupeKey` | string | 100% |  |
| `meta` | object | 100% |  |
| `meta.email` | string | 100% |  |
| `meta.link` | string | 3% |  |
| `meta.reason` | string | 94% |  |
| `meta.tag` | string | 0% |  |
| `organizationId` | null/objectId | 56% |  |
| `outboundMessageId` | objectId | 56% |  |
| `provider` | string | 100% |  |
| `providerMessageId` | string | 100% |  |
| `type` | string | 100% | sent, delivered, bounced, soft_bounced, opened, clicked |


## Platform telemetry

### productevents

1221 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `entryKey` | string | 4% |  |
| `name` | string | 100% |  |
| `occurredAt` | date | 100% | 2026-08-17 .. 2026-12-07 |
| `organizationId` | objectId | 100% |  |
| `props` | object | 1% |  |
| `props.reason` | string | 1% |  |
| `receivedAt` | date | 100% | 2026-08-17 .. 2026-12-07 |
| `releaseKey` | string | 8% |  |
| `sessionId` | string | 100% |  |
| `userId` | objectId | 100% |  |

### apirequestlogs

791 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `apiKeyId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-12-03 .. 2026-12-03 |
| `durationMs` | int | 100% |  |
| `errorCode` | string | 16% |  |
| `externalRef` | string | 23% |  |
| `integrationId` | objectId | 100% |  |
| `ip` | string | 100% |  |
| `keyPrefix` | string | 100% |  |
| `method` | string | 100% |  |
| `onBehalfOf` | objectId | 0% |  |
| `organizationId` | objectId | 100% |  |
| `path` | string | 100% |  |
| `status` | int | 100% |  |

### integrations

7 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `actingMode` | string | 100% | on_behalf_of_agent, legacy_owner, integration |
| `createdAt` | date | 100% | 2026-12-03 .. 2026-12-03 |
| `createdBy` | objectId | 100% |  |
| `description` | string | 0% |  |
| `importJobId` | objectId | 71% |  |
| `ipAllowlist` | array | 0% |  |
| `legacyOwnerUserId` | objectId | 14% |  |
| `mirrorOf` | objectId | 29% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `permissionSetIds` | array | 86% |  |
| `permissionSetIds[]` | objectId | 86% |  |
| `publishAttestation` | object | 86% |  |
| `publishAttestation.acceptedAt` | date | 86% | 2026-12-03 .. 2026-12-03 |
| `publishAttestation.acceptedBy` | objectId | 86% |  |
| `publishAttestation.ip` | string | 86% |  |
| `publishAttestation.textVersion` | string | 86% |  |
| `publishAttestation.userAgent` | string | 86% |  |
| `recordScope` | object | 100% |  |
| `recordScope.teamIds` | array | 0% |  |
| `recordScope.type` | string | 100% | org |
| `serviceUserId` | objectId | 86% |  |
| `status` | string | 100% | active, disabled |
| `updatedAt` | date | 100% | 2026-12-03 .. 2026-12-03 |

### notifications

2809 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `body` | string | 97% |  |
| `createdAt` | date | 100% | 2026-06-24 .. 2026-11-17 |
| `dedupeKey` | string | 49% |  |
| `deliveries` | array | 87% |  |
| `deliveries[]` | object | 87% |  |
| `deliveries[].attemptedAt` | date | 87% | 2026-07-08 .. 2026-11-17 |
| `deliveries[].channel` | string | 87% | in_app, email |
| `deliveries[].error` | string | 0% |  |
| `deliveries[].retryCount` | int | 87% |  |
| `deliveries[].status` | string | 87% | sent, skipped |
| `entity` | string | 97% |  |
| `entityId` | objectId | 97% |  |
| `link` | string | 97% |  |
| `organizationId` | objectId | 74% |  |
| `read` | bool | 100% |  |
| `readAt` | date | 20% | 2026-06-24 .. 2026-11-24 |
| `title` | string | 100% |  |
| `type` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-06-24 .. 2026-11-24 |
| `user` | objectId | 100% |  |


## Other / platform (not PRD-relevant)

### _migration_report

94 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `generatedPermissionSet` | string/null | 12% |  |
| `migratedAt` | date | 100% | 2026-07-06 .. 2026-07-06 |
| `newProfile` | string | 100% |  |
| `oldRoles` | array | 100% |  |
| `oldRoles[]` | string | 100% | user, admin, developer, editor, guest, agency_owner, project_manager, manager |
| `userId` | objectId | 100% |  |

### _migration_user_roles_backup

96 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `roles` | array | 98% |  |
| `roles[]` | string | 98% | user, admin, developer, editor, guest, agency_owner, project_manager, manager |
| `snapshottedAt` | date | 100% | 2026-07-06 .. 2026-07-06 |
| `userId` | objectId | 100% |  |

### agencyleadreportruns

0 documents.

_Empty collection._

### agencyleadreports

0 documents.

_Empty collection._

### announcementreceipts

25 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `announcementId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-08-19 |
| `organizationId` | objectId | 100% |  |
| `reactions` | array | 16% |  |
| `reactions[]` | string | 16% | 🎉, 👏, 🔥 |
| `readAt` | date | 32% | 2026-08-15 .. 2026-08-18 |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-08-19 |
| `userId` | objectId | 100% |  |
| `viewedAt` | date | 60% | 2026-08-15 .. 2026-08-19 |

### announcements

8 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `acknowledgementRequired` | bool | 100% |  |
| `attachments` | array | 12% |  |
| `attachments[]` | object | 12% |  |
| `attachments[].name` | string | 12% |  |
| `attachments[].url` | string | 12% |  |
| `audience` | object | 100% |  |
| `audience.departments` | array | 25% |  |
| `audience.departments[]` | string | 25% |  |
| `audience.employmentStatuses` | array | 0% |  |
| `audience.hierarchyNodeIds` | array | 0% |  |
| `audience.managerUserIds` | array | 0% |  |
| `audience.mode` | string | 100% | company, targeted |
| `audience.officeLocations` | array | 12% |  |
| `audience.officeLocations[]` | string | 12% |  |
| `audience.roles` | array | 0% |  |
| `audience.userIds` | array | 0% |  |
| `authorId` | objectId | 100% |  |
| `body` | string | 100% |  |
| `category` | string | 100% | company, hr |
| `comments` | array | 0% |  |
| `commentsLocked` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-08-18 |
| `deliveryAttemptCount` | int | 100% |  |
| `deliveryCompletedAt` | date | 62% | 2026-08-15 .. 2026-08-15 |
| `deliveryQueuedAt` | date | 62% | 2026-08-15 .. 2026-08-15 |
| `organizationId` | objectId | 100% |  |
| `pinned` | bool | 100% |  |
| `priority` | string | 100% |  |
| `publishedAt` | date | 62% | 2026-08-15 .. 2026-08-15 |
| `searchText` | string | 100% |  |
| `status` | string | 100% | published, draft |
| `tags` | array | 0% |  |
| `title` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-08-18 |

### apikeys

12 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-11-23 .. 2026-12-03 |
| `createdBy` | objectId | 100% |  |
| `credentialType` | string | 92% | api_key, oauth_client |
| `environment` | string | 92% |  |
| `expiresAt` | date | 8% | 2026-11-24 .. 2026-11-24 |
| `hash` | string | 100% |  |
| `integrationId` | objectId | 100% |  |
| `lastUsedAt` | date | 83% | 2026-12-03 .. 2026-12-03 |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `prefix` | string | 100% |  |
| `revokedAt` | date | 58% | 2026-12-03 .. 2026-12-03 |
| `revokedBy` | objectId | 58% |  |
| `scopes` | array | 100% |  |
| `scopes[]` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-12-03 .. 2026-12-03 |

### approvaldelegations

0 documents.

_Empty collection._

### approvalprocesses

313 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `approvalMode` | string | 100% | sequential |
| `authoredBy` | object | 100% |  |
| `authoredBy.email` | string | 100% |  |
| `authoredBy.name` | string | 100% |  |
| `authoredBy.userId` | objectId | 100% |  |
| `changeLog` | array | 98% |  |
| `changeLog[]` | object | 98% |  |
| `changeLog[].action` | string | 98% | create, update |
| `changeLog[].at` | date | 98% | 2026-10-25 .. 2026-11-27 |
| `changeLog[].by` | object | 98% |  |
| `changeLog[].by.email` | string | 98% |  |
| `changeLog[].by.name` | string | 98% |  |
| `changeLog[].by.userId` | objectId | 98% |  |
| `changeLog[].fields` | array | 0% |  |
| `changeLog[].fields[]` | string | 13% |  |
| `changeLog[].version` | int | 98% |  |
| `createdAt` | date | 100% | 2026-10-13 .. 2026-11-27 |
| `description` | string | 97% |  |
| `escalation` | object | 0% |  |
| `escalation.remindAfterDays` | int | 0% |  |
| `isStandard` | bool | 97% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `policy` | object | 98% |  |
| `policy.adminOverride` | bool | 1% |  |
| `policy.earners` | string | 98% |  |
| `policy.excludeAgents` | bool | 98% |  |
| `policy.excludeDealTeam` | bool | 98% |  |
| `policy.excludePayee` | bool | 98% |  |
| `policy.excludeReferrer` | bool | 98% |  |
| `policy.fallback` | object | 98% |  |
| `policy.fallback.approverType` | string | 98% | profile |
| `policy.fallback.profiles` | array | 98% |  |
| `policy.fallback.profiles[]` | string | 98% |  |
| `policy.ifNobody` | string | 98% |  |
| `policy.payeeNeverApproves` | bool | 0% |  |
| `policy.requireComment` | string | 98% |  |
| `policy.submitter` | string | 98% |  |
| `priority` | int | 100% |  |
| `recordTypes` | array | 1% |  |
| `recordTypes[]` | string | 1% | rental |
| `steps` | array | 3% |  |
| `steps[]` | object | 3% |  |
| `steps[].approverType` | string | 3% | user, manager |
| `steps[].key` | string | 3% |  |
| `steps[].label` | string | 3% |  |
| `steps[].managerHops` | int | 1% |  |
| `steps[].userIds` | array | 3% |  |
| `steps[].userIds[]` | objectId | 3% |  |
| `subjectType` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-10-13 .. 2026-11-27 |
| `version` | int | 98% |  |

### approvalrequests

124 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `adminOverride` | bool | 1% |  |
| `approvalMode` | string | 100% | sequential, any |
| `approverChain` | array | 90% |  |
| `approverChain[]` | objectId | 90% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-12-07 |
| `currentApproverIds` | array | 2% |  |
| `currentApproverIds[]` | objectId | 2% |  |
| `currentStep` | int | 100% |  |
| `decisions` | array | 68% |  |
| `decisions[]` | object | 68% |  |
| `decisions[].approvalImageUrl` | string | 2% |  |
| `decisions[].approverId` | objectId | 68% |  |
| `decisions[].comment` | string | 9% |  |
| `decisions[].decidedAt` | date | 68% | 2026-08-15 .. 2026-12-06 |
| `decisions[].decision` | string | 68% |  |
| `decisions[].flags` | array | 1% |  |
| `decisions[].flags[]` | string | 1% |  |
| `decisions[].fulfilledDocumentUrl` | string | 2% |  |
| `decisions[].step` | int | 68% |  |
| `events` | array | 3% |  |
| `events[]` | object | 3% |  |
| `events[].at` | date | 3% | 2026-11-04 .. 2026-12-02 |
| `events[].by` | objectId | 3% |  |
| `events[].note` | string | 3% |  |
| `events[].step` | int | 3% |  |
| `events[].type` | string | 3% | rerouted, withdrawn |
| `flaggedDecision` | bool | 1% |  |
| `lifecycle` | object | 36% |  |
| `lifecycle.allowWithdraw` | bool | 36% |  |
| `lifecycle.remindAfterDays` | int | 1% |  |
| `lifecycle.whilePending` | string | 36% |  |
| `organizationId` | objectId | 100% |  |
| `payload` | object | 71% |  |
| `payload.amountMinor` | int | 31% |  |
| `payload.checkIn` | date | 11% | 2026-08-11 .. 2026-09-28 |
| `payload.checkOut` | date | 7% | 2026-08-11 .. 2026-08-25 |
| `payload.currency` | string | 31% | AED |
| `payload.days` | int/double | 14% |  |
| `payload.deductions` | array | 3% |  |
| `payload.deductions[]` | object | 3% |  |
| `payload.deductions[].active` | bool | 3% |  |
| `payload.deductions[].basis` | string | 2% |  |
| `payload.deductions[].calculation` | string | 2% |  |
| `payload.deductions[].criteria` | object | 2% |  |
| `payload.deductions[].kind` | string | 3% | admin |
| `payload.deductions[].participantRoles` | array | 0% |  |
| `payload.deductions[].ratePercent` | int | 3% |  |
| `payload.deductions[].reasonCode` | string | 2% |  |
| `payload.kind` | string | 30% | base, manager_override, flat |
| `payload.leaveTypeId` | string | 14% | 6a804ea1625fe01fff3a2303, 6a8bf1adaaa0c8d066bb27f2, 6aba1acfdebecee0611f37e1, 6a8420b6a9f32a98d3c10af7, 6a804eb5625fe01fff3a2378 |
| `payload.market` | string | 15% | secondary, primary, rental |
| `payload.opportunityId` | string | 15% |  |
| `payload.opportunitySource` | string | 15% | crm, dealmatcher |
| `payload.reason` | string | 1% |  |
| `payload.reasonCode` | string | 1% |  |
| `payload.sourceCommissionAmount` | int/double | 15% |  |
| `payload.thresholdMinor` | int | 30% |  |
| `payload.transactionId` | string | 1% | 6ae0dab01a4d5a7b22d2569c |
| `payload.vatRatePercent` | int | 28% |  |
| `payload.vatTreatment` | string | 28% |  |
| `payload.year` | int | 14% |  |
| `policy` | object | 41% |  |
| `policy.adminOverride` | bool | 10% |  |
| `policy.earners` | string | 41% |  |
| `policy.excludeAgents` | bool | 41% |  |
| `policy.excludeDealTeam` | bool | 41% |  |
| `policy.excludePayee` | bool | 41% |  |
| `policy.excludeReferrer` | bool | 41% |  |
| `policy.fallback` | object | 41% |  |
| `policy.fallback.approverType` | string | 41% | profile |
| `policy.fallback.profiles` | array | 41% |  |
| `policy.fallback.profiles[]` | string | 41% |  |
| `policy.ifNobody` | string | 41% |  |
| `policy.payeeNeverApproves` | bool | 3% |  |
| `policy.requireComment` | string | 41% |  |
| `policy.submitter` | string | 41% |  |
| `processId` | objectId | 46% |  |
| `processName` | string | 46% |  |
| `processVersion` | int | 41% |  |
| `requesterId` | objectId | 100% |  |
| `routingFallback` | string | 19% |  |
| `status` | string | 100% | approved, pending, cancelled, rejected |
| `stepApprovers` | array | 1% |  |
| `stepApprovers[]` | object | 1% |  |
| `stepApprovers[].approverIds` | array | 1% |  |
| `stepApprovers[].approverIds[]` | objectId | 1% |  |
| `stepApprovers[].key` | string | 1% |  |
| `stepApprovers[].label` | string | 1% |  |
| `stepLabels` | array | 2% |  |
| `stepLabels[]` | string | 2% |  |
| `stepStartedAt` | date | 38% | 2026-11-04 .. 2026-12-07 |
| `subjectId` | objectId | 100% |  |
| `subjectType` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-12-07 |
| `withdrawnAt` | date | 1% | 2026-12-02 .. 2026-12-02 |
| `withdrawnBy` | objectId | 1% |  |

### areawatchlists

0 documents.

_Empty collection._

### assetattachments

0 documents.

_Empty collection._

### assetcategories

0 documents.

_Empty collection._

### assetcustomfields

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-08-15 |
| `createdBy` | objectId | 100% |  |
| `deletedAt` | null | 0% |  |
| `fieldType` | string | 100% | text |
| `helpText` | string | 100% |  |
| `isActive` | bool | 100% |  |
| `isSearchable` | bool | 100% |  |
| `key` | string | 100% |  |
| `label` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `required` | bool | 100% |  |
| `sortOrder` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-08-15 |
| `updatedBy` | objectId | 100% |  |

### assetlifecycleevents

12 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `actorId` | objectId | 100% |  |
| `assetId` | objectId | 100% |  |
| `changes` | array | 58% |  |
| `changes[]` | object | 58% |  |
| `changes[].field` | string | 58% |  |
| `changes[].from` | object/string | 25% |  |
| `changes[].from.assignedAt` | date | 17% | 2026-08-15 .. 2026-08-15 |
| `changes[].from.assignedBy` | objectId | 17% |  |
| `changes[].from.targetId` | objectId | 17% |  |
| `changes[].from.targetLabel` | string | 17% |  |
| `changes[].from.targetType` | string | 17% | employee |
| `changes[].to` | object/string | 58% |  |
| `changes[].to.assignedAt` | date | 17% | 2026-08-15 .. 2026-08-15 |
| `changes[].to.assignedBy` | objectId | 17% |  |
| `changes[].to.currency` | string | 8% | AED |
| `changes[].to.targetId` | objectId | 17% |  |
| `changes[].to.targetLabel` | string | 17% |  |
| `changes[].to.targetType` | string | 17% | employee |
| `changes[].to.vendorName` | string | 8% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-08-18 |
| `eventType` | string | 100% | registered, updated, assigned, reassigned, returned |
| `note` | string | 8% |  |
| `occurredAt` | date | 100% | 2026-08-15 .. 2026-08-18 |
| `organizationId` | objectId | 100% |  |
| `payload` | object | 42% |  |
| `payload.assetCode` | string | 33% |  |
| `payload.assignment` | object | 8% |  |
| `payload.assignment.assignedAt` | date | 8% | 2026-08-15 .. 2026-08-15 |
| `payload.assignment.assignedBy` | objectId | 8% |  |
| `payload.assignment.targetId` | objectId | 8% |  |
| `payload.assignment.targetLabel` | string | 8% |  |
| `payload.assignment.targetType` | string | 8% | employee |
| `payload.status` | string | 33% | available, assigned |
| `source` | string | 100% | api |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-08-18 |

### assetmaintenancerecords

0 documents.

_Empty collection._

### assets

4 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `assetCode` | string | 100% |  |
| `assetTag` | string | 100% |  |
| `assetType` | string | 75% | Hardware, Lap top, SSSS |
| `assignedOn` | date | 50% | 2026-08-15 .. 2026-08-15 |
| `assignedTo` | objectId | 25% |  |
| `assignment` | object | 25% |  |
| `assignment.assignedAt` | date | 25% | 2026-08-15 .. 2026-08-15 |
| `assignment.assignedBy` | objectId | 25% |  |
| `assignment.targetId` | objectId | 25% |  |
| `assignment.targetLabel` | string | 25% |  |
| `assignment.targetType` | string | 25% | employee |
| `barcode` | string | 75% |  |
| `brand` | string | 75% |  |
| `businessUnit` | string | 75% | wwww, 1233, GHJJ |
| `category` | string | 100% | laptop, monitor |
| `costCenter` | string | 75% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-08-18 |
| `createdBy` | objectId | 100% |  |
| `customFieldValues` | object | 0% |  |
| `deletedAt` | null | 0% |  |
| `department` | string | 50% |  |
| `financial` | object | 25% |  |
| `financial.acquisitionValue` | int | 25% |  |
| `financial.currentValue` | int | 25% |  |
| `financial.depreciationMethod` | string | 25% |  |
| `financial.replacementCost` | int | 25% |  |
| `financial.salvageValue` | int | 25% |  |
| `financial.usefulLifeMonths` | int | 25% |  |
| `manufacturer` | string | 75% |  |
| `model` | string | 50% | Macbook, McBook |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `procurement` | object | 50% |  |
| `procurement.currency` | string | 50% | AED |
| `procurement.deliveryDate` | date | 25% | 2026-08-14 .. 2026-08-14 |
| `procurement.invoiceNumber` | string | 25% |  |
| `procurement.purchaseCost` | int | 25% |  |
| `procurement.purchaseDate` | date | 25% | 2026-08-05 .. 2026-08-05 |
| `procurement.purchaseOrderNumber` | string | 25% |  |
| `procurement.vendorName` | string | 50% |  |
| `qrCode` | string | 75% |  |
| `returnedOn` | date | 25% | 2026-08-15 .. 2026-08-15 |
| `serial` | string | 75% |  |
| `serialNumber` | string | 75% |  |
| `status` | string | 100% | available, assigned, returned |
| `statusChangedAt` | date | 100% | 2026-08-15 .. 2026-08-18 |
| `subcategory` | string | 75% | IT, 123, NA |
| `team` | string | 75% |  |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-08-18 |
| `updatedBy` | objectId | 100% |  |
| `warranty` | object | 25% |  |
| `warranty.amcProvider` | string | 25% |  |
| `warranty.expiresAt` | date | 25% | 2026-09-05 .. 2026-09-05 |
| `warranty.provider` | string | 25% |  |
| `warranty.serviceContractReference` | string | 25% |  |
| `warranty.startAt` | date | 25% | 2026-08-01 .. 2026-08-01 |

### assetstatusdefinitions

0 documents.

_Empty collection._

### attendances

24 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 67% |  |
| `_id` | objectId | 100% |  |
| `breaks` | array | 12% |  |
| `breaks[]` | object | 12% |  |
| `breaks[].end` | date | 12% | 2026-08-15 .. 2026-08-24 |
| `breaks[].start` | date | 12% | 2026-08-15 .. 2026-08-24 |
| `checkIn` | date | 71% | 2026-08-10 .. 2026-12-06 |
| `checkOut` | date | 33% | 2026-08-15 .. 2026-08-25 |
| `correctedAt` | date | 33% | 2026-08-15 .. 2026-11-08 |
| `createdAt` | date | 67% | 2026-08-10 .. 2026-10-05 |
| `day` | date | 100% | 2026-08-10 .. 2026-12-06 |
| `gpsIn` | object | 42% |  |
| `gpsIn.lat` | double | 42% |  |
| `gpsIn.lng` | double | 42% |  |
| `gpsOut` | object | 17% |  |
| `gpsOut.lat` | double | 17% |  |
| `gpsOut.lng` | double | 17% |  |
| `lateMark` | bool | 100% |  |
| `leaveGenerated` | bool | 42% |  |
| `leaveRequestIds` | array | 42% |  |
| `leaveRequestIds[]` | objectId | 42% |  |
| `leaveStatusBefore` | string | 8% | present |
| `mode` | string | 100% | office, remote |
| `organizationId` | objectId | 100% |  |
| `status` | string | 100% | present, leave |
| `updatedAt` | date | 100% | 2026-08-10 .. 2026-12-06 |
| `userId` | objectId | 100% |  |
| `workedMinutes` | int | 33% |  |

### auditlogs

18 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `action` | string | 100% | login |
| `actor` | object | 100% |  |
| `actor.email` | string | 100% |  |
| `actor.roles` | array | 100% |  |
| `actor.roles[]` | string | 100% | agency_admin, admin |
| `actor.userId` | string | 100% |  |
| `createdAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `entity` | string | 100% |  |
| `entityId` | string | 100% |  |
| `ip` | string | 100% |  |
| `snapshot` | object | 22% |  |
| `snapshot.via` | string | 22% |  |
| `source` | string | 100% | api |
| `updatedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `userAgent` | string | 100% |  |

### billingsettings

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-27 .. 2026-09-27 |
| `defaultLockedDisplay` | string | 100% |  |
| `downgradeGraceDays` | int | 100% |  |
| `fxSource` | string | 100% | CBUAE peg (USD/AED 3.6725) |
| `fxToAED` | object | 100% |  |
| `fxToAED.AED` | int | 100% |  |
| `fxToAED.USD` | double | 100% |  |
| `invoicePrefix` | string | 100% |  |
| `key` | string | 100% |  |
| `plansEnforced` | bool | 100% |  |
| `starter` | object | 100% |  |
| `starter.lapseGraceDays` | int | 100% |  |
| `starter.planKey` | string | 100% |  |
| `starter.qualifyingListingPlanKeys` | array | 0% |  |
| `starter.seatCap` | int | 100% |  |
| `supplier` | object | 100% |  |
| `supplier.address` | string | 0% |  |
| `supplier.legalName` | string | 100% |  |
| `supplier.trn` | string | 0% |  |
| `updatedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `updatedBy` | objectId | 100% |  |
| `usageInvoiceDay` | int | 100% |  |
| `usageRates` | array | 0% |  |
| `vatRate` | int | 100% |  |

### blogs

10 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `author` | object | 100% |  |
| `author.image` | string | 100% |  |
| `author.name` | string | 100% |  |
| `blogId` | string | 100% |  |
| `categories` | array | 100% |  |
| `categories[]` | string | 100% |  |
| `comments` | array | 0% |  |
| `content` | string | 100% |  |
| `createdAt` | date | 100% | 2025-02-17 .. 2025-11-05 |
| `excerpt` | string | 100% |  |
| `featuredImage` | string | 100% |  |
| `locality` | string | 10% |  |
| `meta` | object | 100% |  |
| `meta.likedBy` | array | 30% |  |
| `meta.likedBy[]` | objectId | 30% |  |
| `meta.likes` | int | 100% |  |
| `meta.readTime` | int | 100% |  |
| `meta.views` | int | 100% |  |
| `seo` | object | 100% |  |
| `seo.validation` | object | 100% |  |
| `seo.validation.checkedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `seo.validation.errors` | array | 100% |  |
| `seo.validation.errors[]` | object | 100% |  |
| `seo.validation.score` | int | 100% |  |
| `seo.validation.validatorVersion` | string | 100% |  |
| `seo.validation.warnings` | array | 100% |  |
| `seo.validation.warnings[]` | object | 100% |  |
| `slug` | string | 100% |  |
| `status` | string | 100% | published |
| `tags` | array | 0% |  |
| `title` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |

### brokerportalconfigs

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `apps` | array | 100% |  |
| `apps[]` | object | 100% |  |
| `apps[].icon` | string | 100% |  |
| `apps[].key` | string | 100% |  |
| `apps[].label` | string | 100% |  |
| `apps[].order` | int | 100% |  |
| `apps[].sectionKeys` | array | 100% |  |
| `apps[].sectionKeys[]` | string | 100% |  |
| `branding` | object | 100% |  |
| `branding.appName` | string | 100% |  |
| `branding.logoUrl` | string | 33% |  |
| `branding.primaryColor` | string | 100% |  |
| `branding.themePreset` | string | 100% |  |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-09-22 |
| `createdBy` | objectId | 33% |  |
| `features` | object | 67% |  |
| `features.announcements` | object | 33% |  |
| `features.announcements.acknowledgement` | object | 33% |  |
| `features.announcements.attachments` | object | 33% |  |
| `features.announcements.categories` | array | 33% |  |
| `features.announcements.categories[]` | object | 33% |  |
| `features.announcements.comments` | object | 33% |  |
| `features.announcements.defaultExpirationDays` | null | 0% |  |
| `features.announcements.defaultStatus` | string | 33% | published |
| `features.announcements.homepage` | object | 33% |  |
| `features.announcements.priorities` | array | 33% |  |
| `features.announcements.priorities[]` | object | 33% |  |
| `features.announcements.reactions` | object | 33% |  |
| `features.dealMatcher` | object | 67% |  |
| `features.dealMatcher.attributes` | object | 67% |  |
| `features.dealMatcher.autoCloseSiblings` | bool | 67% |  |
| `features.dealMatcher.bedroomTolerance` | int | 67% |  |
| `features.dealMatcher.counterRoundCap` | int | 67% |  |
| `features.dealMatcher.maxCandidates` | int | 67% |  |
| `features.dealMatcher.minScore` | int | 67% |  |
| `features.dealMatcher.niceContributionCapPct` | int | 67% |  |
| `features.dealMatcher.priceTolerancePct` | int | 67% |  |
| `features.dealMatcher.sizeTolerancePct` | int | 67% |  |
| `features.dealMatcher.suggestionTtlDays` | int | 67% |  |
| `icm` | object | 100% |  |
| `icm.cutoverAt` | date | 33% | 2026-10-01 .. 2026-10-01 |
| `icm.enabled` | bool | 100% |  |
| `organizationId` | null/objectId | 67% |  |
| `sections` | array | 100% |  |
| `sections[]` | object | 100% |  |
| `sections[].enabled` | bool | 100% |  |
| `sections[].icon` | string | 100% |  |
| `sections[].key` | string | 100% |  |
| `sections[].label` | string | 100% |  |
| `sections[].order` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-11-10 .. 2026-11-30 |

### campaignrecipients

0 documents.

_Empty collection._

### cases

14 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `assignee` | objectId | 7% |  |
| `caseNumber` | string | 100% |  |
| `comments` | array | 0% |  |
| `createdAt` | date | 100% | 2026-09-07 .. 2026-09-18 |
| `createdBy` | objectId | 100% |  |
| `deletedAt` | date | 7% | 2026-09-07 .. 2026-09-07 |
| `description` | string | 86% |  |
| `milestones` | array | 0% |  |
| `organizationId` | objectId | 100% |  |
| `origin` | string | 100% |  |
| `priority` | string | 100% |  |
| `resolvedAt` | date | 43% | 2026-09-07 .. 2026-09-18 |
| `slaBreached` | bool | 100% |  |
| `status` | string | 100% | new, resolved, in_progress, closed, escalated |
| `subject` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-09-07 .. 2026-11-19 |
| `watchers` | array | 0% |  |

### channelsuppressions

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `address` | string | 100% |  |
| `channel` | string | 100% | email |
| `createdAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `note` | string | 100% |  |
| `organizationId` | null | 0% |  |
| `reason` | string | 100% |  |
| `scope` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |

### cobrokesettlementaccesses

28 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `at` | date | 100% | 2026-11-12 .. 2026-11-13 |
| `organizationId` | objectId | 100% |  |
| `route` | string | 100% |  |
| `settlementId` | objectId | 100% |  |
| `userId` | objectId | 100% |  |

### cobrokesettlements

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `agreementId` | objectId | 100% |  |
| `agreementVersion` | int | 100% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-11-13 |
| `currency` | string | 100% | AED |
| `dealMatchId` | objectId | 100% |  |
| `dispute` | object | 100% |  |
| `dispute.at` | date | 100% | 2026-11-12 .. 2026-11-13 |
| `dispute.raisedBySide` | string | 100% |  |
| `dispute.reasonCode` | string | 100% |  |
| `events` | array | 100% |  |
| `events[]` | object | 100% |  |
| `events[].action` | string | 100% | recorded, disputed, confirmed |
| `events[].at` | date | 100% | 2026-11-12 .. 2026-11-13 |
| `events[].from` | string | 100% |  |
| `events[].side` | string | 100% |  |
| `events[].to` | string | 100% |  |
| `events[].userId` | objectId | 100% |  |
| `partyAOrgId` | objectId | 100% |  |
| `partyBOrgId` | objectId | 100% |  |
| `rev` | int | 100% |  |
| `sides` | object | 100% |  |
| `sides.A` | object | 100% |  |
| `sides.A.recordedAt` | date | 50% | 2026-11-12 .. 2026-11-12 |
| `sides.A.reportedGrossMinor` | int | 50% |  |
| `sides.A.reportedReceivedBy` | string | 50% |  |
| `sides.A.reportedShareMinor` | int | 50% |  |
| `sides.A.status` | string | 100% | recorded, none |
| `sides.A.statusAt` | date | 50% | 2026-11-12 .. 2026-11-12 |
| `sides.B` | object | 100% |  |
| `sides.B.confirmedAt` | date | 50% | 2026-11-12 .. 2026-11-12 |
| `sides.B.recordedAt` | date | 100% | 2026-11-12 .. 2026-11-13 |
| `sides.B.reportedGrossMinor` | int | 100% |  |
| `sides.B.reportedReceivedBy` | string | 100% |  |
| `sides.B.reportedShareMinor` | int | 100% |  |
| `sides.B.status` | string | 100% | recorded |
| `sides.B.statusAt` | date | 100% | 2026-11-12 .. 2026-11-13 |
| `status` | string | 100% | disputed |
| `updatedAt` | date | 100% | 2026-11-12 .. 2026-11-13 |

### commissionassignmentrules

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-11-15 .. 2026-11-15 |
| `createdBy` | objectId | 100% |  |
| `effectiveFrom` | date | 100% | 2026-11-15 .. 2026-11-15 |
| `name` | string | 100% |  |
| `order` | int | 100% |  |
| `orderCriteria` | object | 100% |  |
| `orderCriteria.conditions` | array | 100% |  |
| `orderCriteria.conditions[]` | object | 100% |  |
| `orderCriteria.conditions[].field` | string | 100% |  |
| `orderCriteria.conditions[].kind` | string | 100% | condition |
| `orderCriteria.conditions[].operator` | string | 100% |  |
| `orderCriteria.conditions[].value` | string | 100% |  |
| `orderCriteria.kind` | string | 100% | group |
| `orderCriteria.operator` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `planId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-11-15 .. 2026-11-15 |
| `updatedBy` | objectId | 100% |  |
| `userCriteria` | object | 100% |  |
| `userCriteria.children` | array | 100% |  |
| `userCriteria.children[]` | object | 100% |  |
| `userCriteria.children[].field` | string | 100% |  |
| `userCriteria.children[].operator` | string | 100% |  |
| `userCriteria.children[].value` | string/bool | 100% |  |
| `userCriteria.junctions` | array | 100% |  |
| `userCriteria.junctions[]` | string | 100% |  |

### commissionconfigaudits

234 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `action` | string | 100% | create, update, delete, assign, activate, archive, clone, reopen |
| `actorId` | objectId | 100% |  |
| `after` | object/null | 97% |  |
| `after.__v` | int | 87% |  |
| `after._id` | string/objectId | 87% |  |
| `after.acceptedFromIp` | string | 0% |  |
| `after.action` | string | 3% | recorded, disputed, confirmed |
| `after.activatedAt` | string | 10% |  |
| `after.activatedBy` | string | 10% |  |
| `after.active` | bool | 53% |  |
| `after.allocationBasis` | string | 39% |  |
| `after.approvalThresholdMinor` | int | 6% |  |
| `after.archivedAt` | string | 3% |  |
| `after.archivedBy` | string | 3% |  |
| `after.bankCsv` | object | 6% |  |
| `after.bankCsv.delimiter` | string | 6% |  |
| `after.bankCsv.format` | string | 6% |  |
| `after.bankCsv.includeBeneficiary` | bool | 6% |  |
| `after.basis` | string | 40% |  |
| `after.calculationField` | string | 44% |  |
| `after.calculationMode` | string | 24% | allocated |
| `after.cap` | int/double | 3% |  |
| `after.closeRunId` | string | 0% |  |
| `after.code` | string | 26% |  |
| `after.comment` | string | 0% |  |
| `after.confirmedEarlyStages` | array | 1% |  |
| `after.confirmedEarlyStages[]` | string | 1% | Offer |
| `after.createdAt` | string/date | 87% | 2026-11-12 .. 2026-11-12 |
| `after.createdBy` | string | 79% |  |
| `after.criteria` | object | 40% |  |
| `after.criteria.conditions` | array | 4% |  |
| `after.criteria.conditions[]` | object | 4% |  |
| `after.criteria.kind` | string | 40% | group |
| `after.criteria.operator` | string | 40% |  |
| `after.currency` | string | 47% | AED, USD |
| `after.deductions` | array | 0% |  |
| `after.deletedAt` | string | 5% |  |
| `after.detachedAt` | string | 1% |  |
| `after.disputeEscalationHours` | int | 6% |  |
| `after.disputeReasonCodes` | array | 6% |  |
| `after.disputeReasonCodes[]` | string | 6% |  |
| `after.disputeSlaHours` | int | 6% |  |
| `after.effectiveFrom` | string | 39% |  |
| `after.effectiveTo` | string | 6% |  |
| `after.eligibleUserIds` | array | 7% |  |
| `after.eligibleUserIds[]` | string | 7% |  |
| `after.entryCriteria` | object | 5% |  |
| `after.entryCriteria.conditions` | array | 3% |  |
| `after.entryCriteria.conditions[]` | object | 3% |  |
| `after.entryCriteria.field` | string | 1% |  |
| `after.entryCriteria.kind` | string | 5% | group, condition |
| `after.entryCriteria.operator` | string | 5% |  |
| `after.entryCriteria.value` | string | 1% |  |
| `after.floor` | int/double | 2% |  |
| `after.formula` | object | 40% |  |
| `after.formula.amount` | int/double | 3% |  |
| `after.formula.kind` | string | 40% | base, flat, referral, tiered |
| `after.formula.mode` | string | 1% | marginal |
| `after.formula.ratePercent` | int | 33% |  |
| `after.formula.reward` | object | 2% |  |
| `after.formula.tierBasis` | string | 1% | commission |
| `after.formula.tiers` | array | 1% |  |
| `after.formula.tiers[]` | object | 1% |  |
| `after.holdCommissionOnCoBrokeDispute` | bool | 2% |  |
| `after.holdUnpaidBuyerInstallments` | bool | 6% |  |
| `after.incentives` | array | 0% |  |
| `after.incentives[]` | object | 0% |  |
| `after.incentives[].eligibleUserIds` | array | 0% |  |
| `after.incentives[].eligibleUserIds[]` | string | 0% |  |
| `after.incentives[].kind` | string | 0% | accelerator |
| `after.incentives[].monthlySalesTarget` | int | 0% |  |
| `after.incentives[].name` | string | 0% |  |
| `after.incentives[].periodType` | string | 0% | monthly |
| `after.incentives[].ratePercent` | int | 0% |  |
| `after.incentives[].trueUp` | string | 0% |  |
| `after.key` | string | 0% |  |
| `after.label` | string | 0% |  |
| `after.lastRemindedAt` | date | 0% | 2026-11-12 .. 2026-11-12 |
| `after.level` | string | 8% | user, default, role, team |
| `after.libraryRuleId` | string | 17% |  |
| `after.libraryVersion` | int | 17% |  |
| `after.lineApproval` | object | 6% |  |
| `after.lineApproval.mode` | string | 6% | threshold |
| `after.market` | string | 47% | both, secondary, primary |
| `after.marketSettings` | array | 3% |  |
| `after.marketSettings[]` | object | 3% |  |
| `after.marketSettings[].calculateWhen` | string | 3% |  |
| `after.marketSettings[].earlyStages` | array | 0% |  |
| `after.marketSettings[].earlyStages[]` | string | 1% | Offer |
| `after.marketSettings[].eligibilityStage` | string | 3% | Won |
| `after.marketSettings[].eligibilityStages` | array | 3% |  |
| `after.marketSettings[].eligibilityStages[]` | string | 3% | Won, Offer |
| `after.marketSettings[].eligibilityStatus` | string | 3% | approved |
| `after.marketSettings[].market` | string | 3% | primary, secondary, rental |
| `after.marketSettings[].mode` | string | 2% | stages, won |
| `after.metricKey` | string | 0% |  |
| `after.milestoneRelease` | object | 4% |  |
| `after.milestoneRelease.enabled` | bool | 4% |  |
| `after.milestoneRelease.includeSecondary` | bool | 4% |  |
| `after.name` | string | 71% |  |
| `after.order` | int/array | 6% |  |
| `after.orderCriteria` | object | 2% |  |
| `after.orderCriteria.conditions` | array | 1% |  |
| `after.orderCriteria.conditions[]` | object | 1% |  |
| `after.orderCriteria.field` | string | 1% |  |
| `after.orderCriteria.kind` | string | 2% | condition, group |
| `after.orderCriteria.operator` | string | 2% |  |
| `after.orderCriteria.value` | string | 1% |  |
| `after.order[]` | string | 1% |  |
| `after.organizationId` | string/objectId | 87% |  |
| `after.overridePositions` | array | 8% |  |
| `after.overridePositions[]` | object | 8% |  |
| `after.overridePositions[].base` | string | 6% |  |
| `after.overridePositions[].hierarchyNodeId` | string | 8% |  |
| `after.overridePositions[].kind` | string | 8% | percentage |
| `after.overridePositions[].value` | int | 8% |  |
| `after.participantRole` | string | 3% | Overlay Lead, CCO |
| `after.payeeId` | objectId/string | 1% |  |
| `after.payoutCadence` | string | 7% |  |
| `after.period` | string | 1% | 2026-11 |
| `after.plan` | object | 2% |  |
| `after.plan.__v` | int | 2% |  |
| `after.plan._id` | string | 2% |  |
| `after.plan.calculationField` | string | 2% |  |
| `after.plan.calculationMode` | string | 2% | allocated |
| `after.plan.code` | string | 2% |  |
| `after.plan.createdAt` | string | 2% |  |
| `after.plan.createdBy` | string | 2% |  |
| `after.plan.currency` | string | 2% | AED |
| `after.plan.effectiveFrom` | string | 2% |  |
| `after.plan.entryCriteria` | object | 1% |  |
| `after.plan.market` | string | 2% | both, rental |
| `after.plan.name` | string | 2% |  |
| `after.plan.organizationId` | string | 2% |  |
| `after.plan.planId` | string | 2% |  |
| `after.plan.planNumber` | string | 2% |  |
| `after.plan.recordTypeId` | string | 0% | rental |
| `after.plan.sourceObjectKey` | string | 2% |  |
| `after.plan.status` | string | 2% | draft |
| `after.plan.updatedAt` | string | 2% |  |
| `after.plan.version` | int | 2% |  |
| `after.plan.visibility` | string | 1% |  |
| `after.planId` | string | 31% |  |
| `after.planNumber` | string | 24% |  |
| `after.planSignOff` | string | 6% |  |
| `after.planSnapshotHash` | string | 1% |  |
| `after.planVersionId` | string/objectId | 28% |  |
| `after.priority` | int | 48% |  |
| `after.reason` | string | 0% |  |
| `after.recipientShares` | array | 0% |  |
| `after.recordTypeId` | string | 2% | primary |
| `after.recoveryWindowDays` | int | 6% |  |
| `after.requestedAt` | date | 1% | 2026-11-12 .. 2026-11-12 |
| `after.requireSignedAgreement` | bool | 6% |  |
| `after.requireSignedFormA` | bool | 6% |  |
| `after.requireTitleDeed` | bool | 6% |  |
| `after.requiredEvidence` | array | 0% |  |
| `after.respondedAt` | date | 1% | 2026-11-12 .. 2026-11-12 |
| `after.retainedUntil` | string | 2% |  |
| `after.ruleId` | string | 21% |  |
| `after.ruleNumber` | string | 39% |  |
| `after.ruleType` | string | 39% | base_commission, manager_override, flat_bonus, referral, tiered_rate, accelerator, deduction, clawback |
| `after.rules` | array | 2% |  |
| `after.rules[]` | object | 2% |  |
| `after.rules[].__v` | int | 2% |  |
| `after.rules[]._id` | string | 2% |  |
| `after.rules[].active` | bool | 2% |  |
| `after.rules[].allocationBasis` | string | 2% |  |
| `after.rules[].basis` | string | 2% |  |
| `after.rules[].calculationField` | string | 1% |  |
| `after.rules[].cap` | int | 1% |  |
| `after.rules[].createdAt` | string | 2% |  |
| `after.rules[].createdBy` | string | 2% |  |
| `after.rules[].criteria` | object | 2% |  |
| `after.rules[].eligibleUserIds` | array | 0% |  |
| `after.rules[].eligibleUserIds[]` | string | 1% |  |
| `after.rules[].floor` | int | 0% |  |
| `after.rules[].formula` | object | 2% |  |
| `after.rules[].incentives` | array | 0% |  |
| `after.rules[].libraryRuleId` | string | 2% |  |
| `after.rules[].libraryVersion` | int | 2% |  |
| `after.rules[].name` | string | 2% |  |
| `after.rules[].organizationId` | string | 2% |  |
| `after.rules[].overridePositions` | array | 0% |  |
| `after.rules[].overridePositions[]` | object | 0% |  |
| `after.rules[].participantRole` | string | 0% | Overlay Lead |
| `after.rules[].payoutCadence` | string | 0% |  |
| `after.rules[].planVersionId` | string | 2% |  |
| `after.rules[].priority` | int | 2% |  |
| `after.rules[].recipientShares` | array | 0% |  |
| `after.rules[].ruleNumber` | string | 2% |  |
| `after.rules[].ruleType` | string | 2% | base_commission, flat_bonus, manager_override |
| `after.rules[].sourceObjectKey` | string | 2% |  |
| `after.rules[].stopOnMatch` | bool | 2% |  |
| `after.rules[].targetGate` | object | 0% |  |
| `after.rules[].updatedAt` | string | 2% |  |
| `after.source` | string | 0% | csv |
| `after.sourceObjectKey` | string | 64% |  |
| `after.sourcePolicies` | array | 0% |  |
| `after.splitTemplateCount` | int | 2% |  |
| `after.statementDelivery` | object | 6% |  |
| `after.statementDelivery.whatsappNotice` | bool | 6% |  |
| `after.status` | string | 31% |  |
| `after.stopOnMatch` | bool | 40% |  |
| `after.targetGate` | object | 1% |  |
| `after.targetGate.bands` | array | 0% |  |
| `after.targetGate.minimumAttainmentPercent` | int | 1% |  |
| `after.targetGate.periodType` | string | 1% | monthly |
| `after.targetKey` | string | 7% |  |
| `after.testDealTriedAt` | date | 6% | 2026-11-12 .. 2026-11-12 |
| `after.unit` | string | 0% | calls |
| `after.updatedAt` | string/date | 87% | 2026-11-12 .. 2026-11-13 |
| `after.updatedBy` | string/objectId | 11% |  |
| `after.userCriteria` | object | 3% |  |
| `after.userCriteria.children` | array | 3% |  |
| `after.userCriteria.children[]` | object | 3% |  |
| `after.userCriteria.junctions` | array | 0% |  |
| `after.userCriteria.junctions[]` | string | 0% |  |
| `after.value` | int | 0% |  |
| `after.vatRatePercent` | int | 6% |  |
| `after.vatTreatment` | string | 6% |  |
| `after.version` | int | 47% |  |
| `after.visibility` | string | 19% |  |
| `before` | null/object | 43% |  |
| `before.__v` | int | 36% |  |
| `before._id` | string/objectId | 36% |  |
| `before.action` | string | 3% | recorded, disputed, confirmed |
| `before.activatedAt` | string | 6% |  |
| `before.activatedBy` | string | 6% |  |
| `before.active` | bool | 13% |  |
| `before.allocationBasis` | string | 6% |  |
| `before.approvalThresholdMinor` | int | 6% |  |
| `before.archivedAt` | string | 0% |  |
| `before.archivedBy` | string | 0% |  |
| `before.bankCsv` | object | 6% |  |
| `before.bankCsv.delimiter` | string | 6% |  |
| `before.bankCsv.format` | string | 6% |  |
| `before.bankCsv.includeBeneficiary` | bool | 6% |  |
| `before.basis` | string | 6% |  |
| `before.calculationField` | string | 21% |  |
| `before.calculationMode` | string | 14% | allocated |
| `before.cap` | int | 1% |  |
| `before.code` | string | 16% |  |
| `before.createdAt` | string/date | 36% | 2026-11-12 .. 2026-11-12 |
| `before.createdBy` | string | 29% |  |
| `before.criteria` | object | 6% |  |
| `before.criteria.conditions` | array | 1% |  |
| `before.criteria.conditions[]` | object | 1% |  |
| `before.criteria.kind` | string | 6% | group |
| `before.criteria.operator` | string | 6% |  |
| `before.currency` | string | 19% | AED, USD |
| `before.deductions` | array | 0% |  |
| `before.disputeEscalationHours` | int | 6% |  |
| `before.disputeReasonCodes` | array | 6% |  |
| `before.disputeReasonCodes[]` | string | 6% |  |
| `before.disputeSlaHours` | int | 6% |  |
| `before.effectiveFrom` | string | 23% |  |
| `before.effectiveTo` | string | 1% |  |
| `before.eligibleUserIds` | array | 1% |  |
| `before.eligibleUserIds[]` | string | 1% |  |
| `before.entryCriteria` | object | 4% |  |
| `before.entryCriteria.conditions` | array | 3% |  |
| `before.entryCriteria.conditions[]` | object | 3% |  |
| `before.entryCriteria.field` | string | 1% |  |
| `before.entryCriteria.kind` | string | 4% | group, condition |
| `before.entryCriteria.operator` | string | 4% |  |
| `before.entryCriteria.value` | string | 1% |  |
| `before.floor` | int | 0% |  |
| `before.formula` | object | 6% |  |
| `before.formula.amount` | int | 0% |  |
| `before.formula.kind` | string | 6% | base, referral, flat, tiered |
| `before.formula.mode` | string | 0% | marginal |
| `before.formula.ratePercent` | int | 5% |  |
| `before.formula.reward` | object | 0% |  |
| `before.formula.tierBasis` | string | 0% | commission |
| `before.formula.tiers` | array | 0% |  |
| `before.formula.tiers[]` | object | 0% |  |
| `before.holdCommissionOnCoBrokeDispute` | bool | 1% |  |
| `before.holdUnpaidBuyerInstallments` | bool | 6% |  |
| `before.incentives` | array | 0% |  |
| `before.lastRemindedAt` | date | 0% | 2026-11-12 .. 2026-11-12 |
| `before.level` | string | 3% | user, default |
| `before.libraryRuleId` | string | 3% |  |
| `before.libraryVersion` | int | 3% |  |
| `before.lineApproval` | object | 6% |  |
| `before.lineApproval.mode` | string | 6% | threshold |
| `before.market` | string | 19% | both, secondary, rental, primary |
| `before.marketSettings` | array | 3% |  |
| `before.marketSettings[]` | object | 3% |  |
| `before.marketSettings[].calculateWhen` | string | 3% |  |
| `before.marketSettings[].earlyStages` | array | 0% |  |
| `before.marketSettings[].earlyStages[]` | string | 1% | Offer |
| `before.marketSettings[].eligibilityStage` | string | 3% | Won, New |
| `before.marketSettings[].eligibilityStages` | array | 3% |  |
| `before.marketSettings[].eligibilityStages[]` | string | 3% | Won, Offer, New |
| `before.marketSettings[].eligibilityStatus` | string | 3% | approved |
| `before.marketSettings[].market` | string | 3% | primary, secondary, rental |
| `before.marketSettings[].mode` | string | 2% | stages, won |
| `before.milestoneRelease` | object | 4% |  |
| `before.milestoneRelease.enabled` | bool | 4% |  |
| `before.milestoneRelease.includeSecondary` | bool | 4% |  |
| `before.name` | string | 26% |  |
| `before.order` | array/int | 5% |  |
| `before.orderCriteria` | object | 1% |  |
| `before.orderCriteria.conditions` | array | 0% |  |
| `before.orderCriteria.conditions[]` | object | 0% |  |
| `before.orderCriteria.field` | string | 1% |  |
| `before.orderCriteria.kind` | string | 1% | condition, group |
| `before.orderCriteria.operator` | string | 1% |  |
| `before.orderCriteria.value` | string | 1% |  |
| `before.order[]` | string | 1% |  |
| `before.organizationId` | string/objectId | 36% |  |
| `before.overridePositions` | array | 1% |  |
| `before.overridePositions[]` | object | 1% |  |
| `before.overridePositions[].base` | string | 1% |  |
| `before.overridePositions[].hierarchyNodeId` | string | 1% |  |
| `before.overridePositions[].kind` | string | 1% | percentage |
| `before.overridePositions[].value` | int | 1% |  |
| `before.participantRole` | string | 0% | CCO |
| `before.payeeId` | objectId | 1% |  |
| `before.payoutCadence` | string | 2% |  |
| `before.period` | string | 0% | 2026-11 |
| `before.planId` | string | 20% |  |
| `before.planNumber` | string | 14% |  |
| `before.planSignOff` | string | 6% |  |
| `before.planSnapshotHash` | string | 1% |  |
| `before.planVersionId` | string/objectId | 6% |  |
| `before.priority` | int | 8% |  |
| `before.recipientShares` | array | 0% |  |
| `before.recordTypeId` | string | 1% | rental, primary |
| `before.recoveryWindowDays` | int | 6% |  |
| `before.requestedAt` | date | 1% | 2026-11-12 .. 2026-11-12 |
| `before.requireSignedAgreement` | bool | 6% |  |
| `before.requireSignedFormA` | bool | 6% |  |
| `before.requireTitleDeed` | bool | 6% |  |
| `before.requiredEvidence` | array | 0% |  |
| `before.retainedUntil` | string | 3% |  |
| `before.ruleId` | string | 3% |  |
| `before.ruleNumber` | string | 6% |  |
| `before.ruleType` | string | 6% | manager_override, base_commission, flat_bonus, deduction, referral, tiered_rate, clawback, accelerator |
| `before.sourceObjectKey` | string | 21% |  |
| `before.sourcePolicies` | array | 0% |  |
| `before.statementDelivery` | object | 6% |  |
| `before.statementDelivery.whatsappNotice` | bool | 6% |  |
| `before.status` | string | 20% | draft, active, recorded, open, pending, archived, closed |
| `before.stopOnMatch` | bool | 6% |  |
| `before.targetGate` | object | 0% |  |
| `before.targetGate.bands` | array | 0% |  |
| `before.targetGate.minimumAttainmentPercent` | int | 0% |  |
| `before.targetGate.periodType` | string | 0% | monthly |
| `before.targetKey` | string | 2% |  |
| `before.testDealTriedAt` | date | 6% | 2026-11-12 .. 2026-11-12 |
| `before.updatedAt` | string/date | 36% | 2026-11-12 .. 2026-11-13 |
| `before.updatedBy` | string/objectId | 10% |  |
| `before.userCriteria` | object | 3% |  |
| `before.userCriteria.children` | array | 3% |  |
| `before.userCriteria.children[]` | object | 3% |  |
| `before.userCriteria.junctions` | array | 0% |  |
| `before.vatRatePercent` | int | 6% |  |
| `before.vatTreatment` | string | 6% |  |
| `before.version` | int | 19% |  |
| `before.visibility` | string | 12% |  |
| `changedAt` | date | 100% | 2026-10-01 .. 2026-12-07 |
| `entityId` | objectId | 100% |  |
| `entityType` | string | 100% |  |
| `organizationId` | objectId | 100% |  |

### commissionplanacceptances

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `acceptedFromIp` | string | 50% |  |
| `comment` | string | 50% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `lastRemindedAt` | date | 50% | 2026-11-12 .. 2026-11-12 |
| `organizationId` | objectId | 100% |  |
| `payeeId` | objectId | 100% |  |
| `planSnapshotHash` | string | 100% |  |
| `planVersionId` | objectId | 100% |  |
| `requestedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `respondedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `status` | string | 100% | declined, accepted |
| `updatedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |

### commissionplanrules

208 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `allocationBasis` | string | 99% |  |
| `basis` | string | 100% |  |
| `calculationField` | string | 85% |  |
| `cap` | int/double | 26% |  |
| `createdAt` | date | 100% | 2026-10-01 .. 2026-11-28 |
| `createdBy` | objectId | 100% |  |
| `criteria` | object | 100% |  |
| `criteria.conditions` | array | 11% |  |
| `criteria.conditions[]` | object | 11% |  |
| `criteria.conditions[].customFieldKey` | string | 0% |  |
| `criteria.conditions[].field` | string | 11% |  |
| `criteria.conditions[].kind` | string | 11% | condition |
| `criteria.conditions[].object` | string | 0% |  |
| `criteria.conditions[].operator` | string | 11% |  |
| `criteria.conditions[].value` | int/string | 11% |  |
| `criteria.field` | string | 69% |  |
| `criteria.kind` | string | 100% | condition, group |
| `criteria.operator` | string | 100% |  |
| `criteria.value` | int/string | 69% |  |
| `detachedAt` | date | 1% | 2026-11-12 .. 2026-11-13 |
| `eligibleUserIds` | array | 81% |  |
| `eligibleUserIds[]` | objectId | 81% |  |
| `floor` | int/double | 13% |  |
| `formula` | object | 100% |  |
| `formula.amount` | int/double | 20% |  |
| `formula.kind` | string | 100% | base, flat, referral, tiered |
| `formula.mode` | string | 7% | cumulative |
| `formula.ratePercent` | int | 65% |  |
| `formula.reward` | object | 8% |  |
| `formula.reward.kind` | string | 8% | percentage |
| `formula.reward.value` | int | 8% |  |
| `formula.tierBasis` | string | 7% | commission, attainment_percent |
| `formula.tiers` | array | 7% |  |
| `formula.tiers[]` | object | 7% |  |
| `formula.tiers[].ratePercent` | int | 7% |  |
| `formula.tiers[].threshold` | int | 7% |  |
| `incentives` | array | 0% |  |
| `incentives[]` | object | 0% |  |
| `incentives[].eligibleUserIds` | array | 0% |  |
| `incentives[].eligibleUserIds[]` | string | 0% |  |
| `incentives[].kind` | string | 0% | accelerator |
| `incentives[].monthlySalesTarget` | int | 0% |  |
| `incentives[].name` | string | 0% |  |
| `incentives[].periodType` | string | 0% | monthly |
| `incentives[].ratePercent` | int | 0% |  |
| `incentives[].trueUp` | string | 0% |  |
| `libraryRuleId` | objectId | 96% |  |
| `libraryVersion` | int | 96% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `overridePositions` | array | 4% |  |
| `overridePositions[]` | object | 4% |  |
| `overridePositions[].base` | string | 3% |  |
| `overridePositions[].hierarchyNodeId` | string | 4% |  |
| `overridePositions[].kind` | string | 4% | percentage |
| `overridePositions[].value` | int | 4% |  |
| `participantRole` | string | 1% | Overlay Lead |
| `payoutCadence` | string | 81% |  |
| `planVersionId` | objectId | 100% |  |
| `priority` | int | 100% |  |
| `recipientShares` | array | 7% |  |
| `recipientShares[]` | object | 7% |  |
| `recipientShares[].agencyShare` | bool | 7% |  |
| `recipientShares[].kind` | string | 7% | percent |
| `recipientShares[].role` | string | 7% | CX26 National Manager, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 Branch Manager, Selling Agent |
| `recipientShares[].value` | int | 7% |  |
| `retainedUntil` | date | 13% | 2033-01-15 .. 2033-11-15 |
| `ruleNumber` | string | 99% |  |
| `ruleType` | string | 99% |  |
| `sourceObjectKey` | string | 99% |  |
| `stopOnMatch` | bool | 100% |  |
| `targetGate` | object | 28% |  |
| `targetGate.bands` | array | 14% |  |
| `targetGate.bands[]` | object | 14% |  |
| `targetGate.bands[].fromPercent` | int | 14% |  |
| `targetGate.bands[].ratePercent` | int/double | 14% |  |
| `targetGate.bands[].toPercent` | int | 14% |  |
| `targetGate.minimumAttainmentPercent` | int | 28% |  |
| `targetGate.periodType` | string | 28% | monthly |
| `updatedAt` | date | 100% | 2026-10-01 .. 2026-11-28 |

### commissionrulelibraries

134 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `allocationBasis` | string | 100% |  |
| `basis` | string | 100% |  |
| `calculationField` | string | 84% |  |
| `cap` | int/double | 15% |  |
| `createdAt` | date | 100% | 2026-10-09 .. 2026-12-07 |
| `createdBy` | objectId | 100% |  |
| `criteria` | object | 100% |  |
| `criteria.conditions` | array | 8% |  |
| `criteria.conditions[]` | object | 8% |  |
| `criteria.conditions[].customFieldKey` | string | 1% |  |
| `criteria.conditions[].field` | string | 8% |  |
| `criteria.conditions[].kind` | string | 8% | condition |
| `criteria.conditions[].object` | string | 1% |  |
| `criteria.conditions[].operator` | string | 8% |  |
| `criteria.conditions[].value` | int/string | 8% |  |
| `criteria.field` | string | 63% |  |
| `criteria.kind` | string | 100% | condition, group |
| `criteria.operator` | string | 100% |  |
| `criteria.value` | int/string | 63% |  |
| `currency` | string | 100% | AED |
| `deletedAt` | date | 5% | 2026-11-02 .. 2026-11-02 |
| `eligibleUserIds` | array | 75% |  |
| `eligibleUserIds[]` | objectId | 75% |  |
| `floor` | int/double | 8% |  |
| `formula` | object | 100% |  |
| `formula.amount` | int/double | 16% |  |
| `formula.kind` | string | 100% | base, flat, referral, tiered |
| `formula.mode` | string | 8% | cumulative, marginal |
| `formula.ratePercent` | int | 66% |  |
| `formula.reward` | object | 10% |  |
| `formula.reward.kind` | string | 10% | percentage |
| `formula.reward.value` | int | 10% |  |
| `formula.tierBasis` | string | 8% | commission, attainment_percent |
| `formula.tiers` | array | 8% |  |
| `formula.tiers[]` | object | 8% |  |
| `formula.tiers[].ratePercent` | int | 8% |  |
| `formula.tiers[].threshold` | int | 8% |  |
| `incentives` | array | 16% |  |
| `incentives[]` | object | 16% |  |
| `incentives[].eligibleUserIds` | array | 16% |  |
| `incentives[].eligibleUserIds[]` | string | 16% |  |
| `incentives[].kind` | string | 16% | kpi_bonus |
| `incentives[].monthlySalesTarget` | int | 16% |  |
| `incentives[].name` | string | 16% |  |
| `incentives[].periodType` | string | 16% | monthly |
| `incentives[].rewardType` | string | 16% | fixed |
| `incentives[].value` | int | 16% |  |
| `market` | string | 100% | both, primary |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `overridePositions` | array | 6% |  |
| `overridePositions[]` | object | 6% |  |
| `overridePositions[].base` | string | 4% |  |
| `overridePositions[].hierarchyNodeId` | string | 6% |  |
| `overridePositions[].kind` | string | 6% | percentage |
| `overridePositions[].value` | int | 6% |  |
| `participantRole` | string | 2% | Overlay Lead, CCO |
| `payoutCadence` | string | 74% |  |
| `priority` | int | 100% |  |
| `recipientShares` | array | 5% |  |
| `recipientShares[]` | object | 5% |  |
| `recipientShares[].agencyShare` | bool | 5% |  |
| `recipientShares[].kind` | string | 5% | percent |
| `recipientShares[].role` | string | 5% | CX26 National Manager, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 Branch Manager, Selling Agent |
| `recipientShares[].value` | int | 5% |  |
| `retainedUntil` | date | 12% | 2033-01-10 .. 2033-11-15 |
| `ruleId` | objectId | 100% |  |
| `ruleNumber` | string | 100% |  |
| `ruleType` | string | 100% |  |
| `sourceObjectKey` | string | 100% |  |
| `stopOnMatch` | bool | 100% |  |
| `targetGate` | object | 19% |  |
| `targetGate.bands` | array | 10% |  |
| `targetGate.bands[]` | object | 10% |  |
| `targetGate.bands[].fromPercent` | int | 10% |  |
| `targetGate.bands[].ratePercent` | int/double | 10% |  |
| `targetGate.bands[].toPercent` | int | 10% |  |
| `targetGate.minimumAttainmentPercent` | int | 19% |  |
| `targetGate.periodType` | string | 19% | monthly |
| `updatedAt` | date | 100% | 2026-10-12 .. 2026-12-07 |
| `version` | int | 100% |  |

### commissionrules

0 documents.

_Empty collection._

### commissionsalesteams

0 documents.

_Empty collection._

### commissionstatements

0 documents.

_Empty collection._

### companydocuments

0 documents.

_Empty collection._

### connectoroauthstates

0 documents.

_Empty collection._

### connectorsynclogs

0 documents.

_Empty collection._

### connectorwebhookevents

0 documents.

_Empty collection._

### consentlogs

12 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `actorUserId` | objectId | 58% |  |
| `address` | string | 92% |  |
| `basis` | string | 83% |  |
| `channel` | string | 100% | email |
| `createdAt` | date | 100% | 2026-09-28 .. 2026-11-21 |
| `evidence` | string | 42% |  |
| `from` | string | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId/null | 83% |  |
| `recordId` | objectId | 100% |  |
| `source` | string | 100% | agent, form, migration |
| `to` | string | 100% |  |

### contact_fk_remap_journal

23 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `at` | date | 100% | 2026-08-10 .. 2026-08-10 |
| `collection` | string | 100% |  |
| `docId` | objectId | 100% |  |
| `field` | string | 100% |  |
| `from` | objectId | 100% |  |
| `to` | objectId | 100% |  |

### contactaccountrelationships

0 documents.

_Empty collection._

### contractitems

0 documents.

_Empty collection._

### contractoffers

23 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `contractId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-07-15 .. 2026-07-24 |
| `discountKey` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-07-15 .. 2026-07-24 |

### counters

28 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | string | 100% |  |
| `seq` | int | 100% |  |

### courses

0 documents.

_Empty collection._

### creditledgers

639 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `actorUserId` | objectId | 40% |  |
| `amount` | int | 100% |  |
| `apiKeyId` | objectId | 4% |  |
| `balanceAfter` | int | 100% |  |
| `channel` | string | 7% | api, system, portal |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-12-08 |
| `integrationId` | objectId | 4% |  |
| `note` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `refId` | string | 99% |  |
| `refType` | string | 100% | listing, custom_subscription, workflow, subscription, sandbox, admin |
| `reservedAfter` | int | 100% |  |
| `reservedDelta` | int | 100% |  |
| `reversalOf` | objectId | 2% |  |
| `type` | string | 100% | reserve, capture, grant, forfeit, release, refund, adjust |

### creditpackages

9 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `badge` | string | 22% |  |
| `baseCredits` | int | 100% |  |
| `bonusCredits` | int | 100% |  |
| `createdAt` | date | 100% | 2026-06-19 .. 2026-12-01 |
| `description` | string | 22% |  |
| `features` | array | 100% |  |
| `features[]` | string | 100% |  |
| `key` | string | 100% |  |
| `kind` | string | 56% | crm |
| `limits` | object | 56% |  |
| `limits.active_workflows` | int/null | 22% |  |
| `limits.custom_fields_per_object` | int/null | 22% |  |
| `limits.custom_profiles` | int/null | 11% |  |
| `limits.dashboards` | int/null | 11% |  |
| `limits.permission_sets` | int/null | 11% |  |
| `limits.saved_reports` | int/null | 11% |  |
| `limits.storage_gb` | null | 0% |  |
| `name` | string | 100% |  |
| `onboardingFees` | array | 11% |  |
| `onboardingFees[]` | object | 11% |  |
| `onboardingFees[].amount` | int/null | 11% |  |
| `onboardingFees[].inclusions` | array | 11% |  |
| `onboardingFees[].inclusions[]` | string | 11% |  |
| `onboardingFees[].maxSeats` | int/null | 11% |  |
| `onboardingFees[].minSeats` | int | 11% |  |
| `onboardingPolicy` | object | 56% |  |
| `onboardingPolicy.bandTrueUpMonths` | int | 56% |  |
| `onboardingPolicy.waivers` | array | 11% |  |
| `onboardingPolicy.waivers[]` | object | 11% |  |
| `onboardingPolicy.waivers[].maxWaivePct` | int | 11% |  |
| `onboardingPolicy.waivers[].minTermMonths` | int | 11% |  |
| `onboardingPolicy.waivers[].requiresApprovalAbovePct` | int | 11% |  |
| `order` | int | 100% |  |
| `planItems` | array | 0% |  |
| `priceAED` | int | 100% |  |
| `pricing` | object | 56% |  |
| `pricing.billingFrequencies` | array | 56% |  |
| `pricing.billingFrequencies[]` | string | 56% |  |
| `pricing.currency` | string | 56% | USD |
| `pricing.maxSeats` | int | 56% |  |
| `pricing.minSeats` | int | 56% |  |
| `pricing.model` | string | 56% | per_seat_graduated, free |
| `pricing.termMonths` | array | 56% |  |
| `pricing.termMonths[]` | int | 56% |  |
| `pricing.tiers` | array | 44% |  |
| `pricing.tiers[]` | object | 44% |  |
| `pricing.tiers[].unitPrice` | int | 44% |  |
| `pricing.tiers[].upTo` | int | 44% |  |
| `rolloverAllowed` | bool | 100% |  |
| `rolloverMonths` | int | 56% |  |
| `trialDays` | int | 33% |  |
| `trialVisibility` | object | 11% |  |
| `trialVisibility.hiddenApps` | array | 0% |  |
| `trialVisibility.hiddenPaths` | array | 11% |  |
| `trialVisibility.hiddenPaths[]` | string | 11% |  |
| `updatedAt` | date | 100% | 2026-06-23 .. 2026-12-01 |
| `visibilityTier` | string | 100% | none, verified, featured, elite |

### creditpricings

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `actions` | object | 100% |  |
| `actions.ai_report` | int | 100% |  |
| `actions.boost` | int | 100% |  |
| `actions.lead_unlock` | int | 100% |  |
| `actions.rental_listing` | int | 100% |  |
| `actions.sale_listing` | int | 100% |  |
| `createdAt` | date | 100% | 2026-06-19 .. 2026-06-19 |
| `key` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-06-23 .. 2026-06-23 |

### creditrollovers

0 documents.

_Empty collection._

### crmlistpreferences

36 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `activeViewId` | null/string | 14% |  |
| `createdAt` | date | 100% | 2026-10-05 .. 2026-12-08 |
| `defaultView` | object/null | 39% |  |
| `defaultView.columns` | array | 19% |  |
| `defaultView.columns[]` | string | 19% |  |
| `defaultView.filters` | object | 8% |  |
| `defaultView.filters.agent` | string | 8% |  |
| `defaultView.filters.city` | string | 8% | all |
| `defaultView.filters.status` | string | 8% | all |
| `defaultView.filters.tx` | string | 8% |  |
| `defaultView.filters.type` | string | 8% | all |
| `defaultView.fitMode` | string | 39% | fit |
| `defaultView.sortBy` | string | 39% |  |
| `defaultView.sortDir` | string | 39% |  |
| `defaultView.updatedAt` | double | 39% |  |
| `defaultView.widths` | object | 36% |  |
| `defaultView.widths.Assigned` | int | 6% |  |
| `defaultView.widths.Contact` | int | 3% |  |
| `defaultView.widths.Created` | int | 3% |  |
| `defaultView.widths.Deal type` | int | 3% |  |
| `defaultView.widths.Finalized` | int | 3% |  |
| `defaultView.widths.Grants` | int | 3% |  |
| `defaultView.widths.Handover` | int | 3% |  |
| `defaultView.widths.Listing` | int | 6% |  |
| `defaultView.widths.Name` | int | 3% |  |
| `defaultView.widths.Price` | int | 3% |  |
| `defaultView.widths.Process` | int | 3% |  |
| `defaultView.widths.Profile` | int | 3% |  |
| `defaultView.widths.Properties` | int | 3% |  |
| `defaultView.widths.Property status` | int | 6% |  |
| `defaultView.widths.Property type` | int | 3% |  |
| `defaultView.widths.Service` | int | 3% |  |
| `defaultView.widths.Source` | int | 3% |  |
| `defaultView.widths.Status` | int | 14% |  |
| `defaultView.widths.Status reason` | int | 3% |  |
| `defaultView.widths.Type` | int | 3% |  |
| `defaultView.widths.User` | int | 3% |  |
| `defaultView.widths.Users` | int | 3% |  |
| `defaultView.widths.Workflow` | int | 3% |  |
| `defaultView.widths.actions` | int | 3% |  |
| `drafts` | object | 53% |  |
| `drafts.6af2e40938cde55372a799f2` | object | 3% |  |
| `drafts.6af2e40938cde55372a799f2.baseUpdatedAt` | string | 3% |  |
| `drafts.6af2e40938cde55372a799f2.columns` | array | 3% |  |
| `drafts.6af2e40938cde55372a799f2.columns[]` | string | 3% |  |
| `drafts.6af2e40938cde55372a799f2.filters` | object | 3% |  |
| `drafts.6af2e40938cde55372a799f2.fitMode` | string | 3% | fit |
| `drafts.6af2e40938cde55372a799f2.sortBy` | string | 3% |  |
| `drafts.6af2e40938cde55372a799f2.sortDir` | string | 3% |  |
| `drafts.6af2e40938cde55372a799f2.updatedAt` | double | 3% |  |
| `drafts.6af2e40938cde55372a799f2.widths` | object | 3% |  |
| `drafts.6af86d028077971270b9003c` | object | 3% |  |
| `drafts.6af86d028077971270b9003c.baseUpdatedAt` | string | 3% |  |
| `drafts.6af86d028077971270b9003c.columns` | array | 3% |  |
| `drafts.6af86d028077971270b9003c.columns[]` | string | 3% |  |
| `drafts.6af86d028077971270b9003c.filters` | object | 3% |  |
| `drafts.6af86d028077971270b9003c.fitMode` | string | 3% | fit |
| `drafts.6af86d028077971270b9003c.sortBy` | string | 3% |  |
| `drafts.6af86d028077971270b9003c.sortDir` | string | 3% |  |
| `drafts.6af86d028077971270b9003c.updatedAt` | double | 3% |  |
| `drafts.6af86d028077971270b9003c.widths` | object | 3% |  |
| `drafts.6b014d69624799e600fc3e75` | object | 3% |  |
| `drafts.6b014d69624799e600fc3e75.baseUpdatedAt` | string | 3% |  |
| `drafts.6b014d69624799e600fc3e75.columns` | array | 3% |  |
| `drafts.6b014d69624799e600fc3e75.columns[]` | string | 3% |  |
| `drafts.6b014d69624799e600fc3e75.filters` | object | 3% |  |
| `drafts.6b014d69624799e600fc3e75.fitMode` | string | 3% | fit |
| `drafts.6b014d69624799e600fc3e75.sortBy` | string | 3% |  |
| `drafts.6b014d69624799e600fc3e75.sortDir` | string | 3% |  |
| `drafts.6b014d69624799e600fc3e75.updatedAt` | double | 3% |  |
| `drafts.6b014d69624799e600fc3e75.widths` | object | 3% |  |
| `drafts.default` | object | 47% |  |
| `drafts.default.columns` | array | 47% |  |
| `drafts.default.columns[]` | string | 47% |  |
| `drafts.default.filters` | object | 14% |  |
| `drafts.default.fitMode` | string | 47% | fit, fixed |
| `drafts.default.sortBy` | string | 47% |  |
| `drafts.default.sortDir` | string | 47% |  |
| `drafts.default.updatedAt` | double | 47% |  |
| `drafts.default.widths` | object | 31% |  |
| `object` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-10-05 .. 2026-12-08 |
| `userId` | objectId | 100% |  |

### crmsavedviews

4 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `columns` | array | 100% |  |
| `columns[]` | string | 100% |  |
| `createdAt` | date | 100% | 2026-11-10 .. 2026-11-21 |
| `filters` | object | 75% |  |
| `filters.agent` | string | 75% |  |
| `filters.city` | string | 75% | all |
| `filters.status` | string | 75% | all |
| `filters.tx` | string | 75% |  |
| `filters.type` | string | 75% | all |
| `fitMode` | string | 100% | fit |
| `name` | string | 100% |  |
| `object` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `shared` | bool | 100% |  |
| `sortBy` | string | 100% |  |
| `sortDir` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-11-10 .. 2026-11-21 |
| `widths` | object | 100% |  |
| `widths.Assigned` | int | 25% |  |
| `widths.Contact` | int | 25% |  |
| `widths.Created` | int | 25% |  |
| `widths.Listing` | int | 50% |  |
| `widths.Price` | int | 50% |  |
| `widths.Properties` | int | 25% |  |
| `widths.Property status` | int | 50% |  |
| `widths.Property type` | int | 25% |  |
| `widths.Service` | int | 25% |  |
| `widths.Source` | int | 25% |  |
| `widths.Status` | int | 100% |  |
| `widths.Status reason` | int | 50% |  |
| `widths.actions` | int | 50% |  |

### currencies

50 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `code` | string | 100% |  |
| `createdAt` | date | 100% | 2026-04-17 .. 2026-04-26 |
| `currencyId` | string | 100% |  |
| `isBaseCurrency` | bool | 100% |  |
| `lastSyncedAt` | date | 100% | 2026-04-26 .. 2026-04-26 |
| `name` | string | 100% |  |
| `nationality` | string | 100% |  |
| `rate` | int/double | 100% |  |
| `symbol` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-07-10 .. 2026-07-10 |

### customobjectdefinitions

0 documents.

_Empty collection._

### customsubscriptions

21 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-07-15 .. 2026-09-01 |
| `createdBy` | objectId | 100% |  |
| `currentCycleIndex` | int | 100% |  |
| `customMonthlyCredits` | int | 100% |  |
| `cycleStart` | date | 100% | 2026-11-01 .. 2026-12-07 |
| `discountSchedule` | array | 90% |  |
| `discountSchedule[]` | object | 90% |  |
| `discountSchedule[].discountPercent` | int | 90% |  |
| `discountSchedule[].month` | int | 90% |  |
| `durationMonths` | int | 100% |  |
| `endDate` | date | 95% | 2026-11-30 .. 2026-12-31 |
| `features` | array | 100% |  |
| `features[]` | string | 100% |  |
| `grantedThisCycle` | int | 100% |  |
| `lastGrantedCycleIndex` | int | 100% |  |
| `organizationId` | objectId | 100% |  |
| `renewalDate` | date | 100% | 2026-12-01 .. 2027-01-07 |
| `rolloverEnabled` | bool | 100% |  |
| `rolloverMonths` | int | 100% |  |
| `status` | string | 100% | active, cancelled |
| `updatedAt` | date | 100% | 2026-11-15 .. 2026-12-07 |
| `visibilityTier` | string | 100% | none |

### dashboards

14 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-18 .. 2026-12-07 |
| `createdBy` | objectId | 100% |  |
| `dateRange` | object | 7% |  |
| `dateRange.field` | string | 7% |  |
| `dateRange.preset` | string | 7% |  |
| `description` | string | 93% |  |
| `folderId` | objectId | 29% |  |
| `isTemplate` | bool | 100% |  |
| `layout` | array | 93% |  |
| `layout[]` | object | 93% |  |
| `layout[].h` | int | 93% |  |
| `layout[].w` | int | 93% |  |
| `layout[].widgetId` | string | 93% |  |
| `layout[].x` | int | 93% |  |
| `layout[].y` | int | 93% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `shares` | array | 0% |  |
| `templateKey` | string | 7% |  |
| `updatedAt` | date | 100% | 2026-09-18 .. 2026-12-07 |
| `visibility` | string | 100% |  |
| `widgets` | array | 93% |  |
| `widgets[]` | object | 93% |  |
| `widgets[].appliesTo` | object | 93% |  |
| `widgets[].appliesTo.dashboardFilters` | bool | 93% |  |
| `widgets[].appliesTo.dateRange` | bool | 93% |  |
| `widgets[].chartType` | string | 86% |  |
| `widgets[].dateField` | string | 50% |  |
| `widgets[].display` | string | 93% |  |
| `widgets[].filters` | object/null | 7% |  |
| `widgets[].filters.children` | array | 7% |  |
| `widgets[].filters.children[]` | object | 7% |  |
| `widgets[].filters.junctions` | array | 7% |  |
| `widgets[].filters.junctions[]` | string | 7% |  |
| `widgets[].maxRows` | int | 93% |  |
| `widgets[].options` | object | 7% |  |
| `widgets[].options.colors` | object | 7% |  |
| `widgets[].options.compare` | string | 7% |  |
| `widgets[].options.dataLabels` | bool | 7% |  |
| `widgets[].options.goal` | int | 7% |  |
| `widgets[].options.goalLabel` | string | 7% |  |
| `widgets[].options.legend` | string | 7% |  |
| `widgets[].options.palette` | string | 7% |  |
| `widgets[].options.showAverage` | bool | 7% |  |
| `widgets[].options.smooth` | bool | 7% |  |
| `widgets[].options.sort` | string | 7% |  |
| `widgets[].options.sparkline` | bool | 7% |  |
| `widgets[].options.topN` | int/null | 7% |  |
| `widgets[].options.variant` | string | 7% |  |
| `widgets[].source` | object | 93% |  |
| `widgets[].source.builtin` | string | 64% |  |
| `widgets[].source.kind` | string | 93% | report, builtin |
| `widgets[].source.reportId` | objectId | 86% |  |
| `widgets[].title` | string | 93% |  |
| `widgets[].widgetId` | string | 93% |  |

### deletedrecords

69 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `assigneeId` | objectId | 29% |  |
| `createdAt` | date | 100% | 2026-08-17 .. 2026-12-08 |
| `deletedAt` | date | 100% | 2026-08-17 .. 2026-12-08 |
| `deletedBy` | object | 100% |  |
| `deletedBy.email` | string | 100% |  |
| `deletedBy.userId` | string | 100% |  |
| `entity` | string | 100% |  |
| `entityId` | string | 100% |  |
| `label` | string | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `restoredAt` | date | 22% | 2026-08-18 .. 2026-12-07 |
| `restoredBy` | object | 22% |  |
| `restoredBy.email` | string | 22% |  |
| `restoredBy.userId` | string | 22% |  |
| `status` | string | 100% | deleted, restored |
| `sublabel` | string | 70% |  |
| `updatedAt` | date | 100% | 2026-08-18 .. 2026-12-08 |

### discounts

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `appliesForMonths` | int | 100% |  |
| `createdAt` | date | 100% | 2026-07-15 .. 2026-07-15 |
| `key` | string | 100% |  |
| `name` | string | 100% |  |
| `type` | string | 100% | percentage |
| `updatedAt` | date | 100% | 2026-07-15 .. 2026-07-15 |
| `value` | int | 100% |  |

### documentTypes

20 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `automation` | object | 100% |  |
| `automation.autoGenerateOnApproval` | bool | 100% |  |
| `category` | string | 100% |  |
| `categoryKey` | string | 100% |  |
| `code` | string | 35% |  |
| `colorHex` | string | 35% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-09-28 |
| `createdBy` | objectId | 100% |  |
| `defaultAnnualQuota` | int | 35% |  |
| `deletedAt` | date | 60% | 2026-08-18 .. 2026-09-28 |
| `description` | string/null | 20% |  |
| `isActive` | bool | 100% |  |
| `moduleVisibility` | array | 35% |  |
| `moduleVisibility[]` | string | 35% |  |
| `name` | string | 100% |  |
| `nameKey` | string | 100% |  |
| `notificationSettings` | object | 100% |  |
| `notificationSettings.notifyApprovers` | bool | 100% |  |
| `notificationSettings.notifyRequester` | bool | 100% |  |
| `notificationSettings.notifyWhenReady` | bool | 100% |  |
| `organizationId` | objectId | 100% |  |
| `paid` | bool | 35% |  |
| `requestForm` | object | 100% |  |
| `requestForm.allowComments` | bool | 100% |  |
| `requestForm.fields` | array | 0% |  |
| `requestForm.requireAttachments` | bool | 100% |  |
| `requestForm.requireEffectiveDate` | bool | 100% |  |
| `requestWorkflow` | object | 100% |  |
| `requestWorkflow.approvalMode` | string | 100% | sequential |
| `requestWorkflow.approvalSteps` | array | 65% |  |
| `requestWorkflow.approvalSteps[]` | object | 65% |  |
| `requestWorkflow.approvalSteps[].approverType` | string | 65% | manager |
| `requestWorkflow.approvalSteps[].key` | string | 65% |  |
| `requestWorkflow.approvalSteps[].label` | string | 65% |  |
| `requestWorkflow.approvalSteps[].userIds` | array | 0% |  |
| `requestWorkflow.enabled` | bool | 100% |  |
| `requiresApproval` | bool | 35% |  |
| `sortOrder` | int | 100% |  |
| `templateMappings` | array | 10% |  |
| `templateMappings[]` | object | 10% |  |
| `templateMappings[].documentTemplateId` | objectId | 10% |  |
| `templateMappings[].isDefault` | bool | 10% |  |
| `templateMappings[].outputFormat` | string | 10% |  |
| `templateMappings[].sourceObject` | string | 10% | Offer, User |
| `templateMappings[].sourceRecordStrategy` | string | 10% | requester |
| `updatedAt` | date | 100% | 2026-08-18 .. 2026-09-28 |
| `updatedBy` | objectId | 100% |  |

### documentrenderjobs

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attempts` | int | 100% |  |
| `bodyHtml` | string | 100% |  |
| `createdAt` | date | 100% | 2026-08-24 .. 2026-08-24 |
| `documentRequestId` | objectId | 100% |  |
| `documentTemplateId` | objectId | 100% |  |
| `footerHtml` | string | 100% |  |
| `generatedDocumentId` | objectId | 100% |  |
| `headerHtml` | string | 100% |  |
| `isPlatform` | bool | 100% |  |
| `lockedAt` | date | 100% | 2026-08-24 .. 2026-08-24 |
| `mergeSystemFields` | object | 100% |  |
| `mergeSystemFields.approvalDate` | string | 100% |  |
| `mergeSystemFields.documentNumber` | string | 100% |  |
| `mergeSystemFields.requestDate` | string | 100% |  |
| `mergeSystemFields.requestType` | string | 100% | Document 1 |
| `mergeSystemFields.requesterName` | string | 0% |  |
| `organizationId` | objectId | 100% |  |
| `outputFormat` | string | 100% |  |
| `requestedBy` | objectId | 100% |  |
| `showPageNumbers` | bool | 100% |  |
| `showQrPlaceholder` | bool | 100% |  |
| `showSignaturePlaceholder` | bool | 100% |  |
| `sourceObject` | string | 100% | User |
| `sourceRecordId` | objectId | 100% |  |
| `status` | string | 100% | completed |
| `templateDeveloperName` | string | 100% |  |
| `templateName` | string | 100% |  |
| `templateVersion` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-08-24 .. 2026-08-24 |

### documents

0 documents.

_Empty collection._

### documentsequences

0 documents.

_Empty collection._

### documenttemplates

6 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `bodyHtml` | string | 100% |  |
| `category` | string | 100% | Sales, Sal, Projects, HR |
| `clonedFromId` | null/objectId | 17% |  |
| `createdAt` | date | 100% | 2026-08-18 .. 2026-08-24 |
| `createdBy` | objectId | 100% |  |
| `description` | string | 100% |  |
| `developerName` | string | 100% |  |
| `folderId` | null | 0% |  |
| `footerHtml` | string | 100% |  |
| `headerHtml` | string | 100% |  |
| `inheritBranding` | bool | 100% |  |
| `lastModifiedBy` | objectId | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `outputFormats` | array | 100% |  |
| `outputFormats[]` | string | 100% |  |
| `showPageNumbers` | bool | 100% |  |
| `showQrPlaceholder` | bool | 100% |  |
| `showSignaturePlaceholder` | bool | 100% |  |
| `status` | string | 100% | active, draft |
| `supportedObjects` | array | 100% |  |
| `supportedObjects[]` | string | 100% |  |
| `templateType` | string | 100% | pdf |
| `updatedAt` | date | 100% | 2026-08-18 .. 2026-08-24 |
| `version` | int | 100% |  |
| `versions` | array | 0% |  |

### duplicaterules

6 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `action` | string | 100% | warn |
| `activeOn` | object | 100% |  |
| `activeOn.create` | bool | 100% |  |
| `activeOn.import` | bool | 100% |  |
| `activeOn.update` | bool | 100% |  |
| `allowFuzzyTier` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-09-27 .. 2026-09-30 |
| `fields` | array | 100% |  |
| `fields[]` | object | 100% |  |
| `fields[].appliesTo` | string | 33% |  |
| `fields[].label` | string | 100% |  |
| `fields[].matchType` | string | 100% | exact, fuzzy, domain, derived |
| `fields[].path` | string | 100% |  |
| `fields[].weight` | int | 100% |  |
| `isActive` | bool | 100% |  |
| `isSeeded` | bool | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `threshold` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-09-27 .. 2026-09-30 |

### duplicatesets

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-30 .. 2026-09-30 |
| `detectedAt` | date | 100% | 2026-09-30 .. 2026-09-30 |
| `detectedBy` | string | 100% |  |
| `memberIds` | array | 100% |  |
| `memberIds[]` | objectId | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `pairKey` | string | 100% |  |
| `reasons` | array | 100% |  |
| `reasons[]` | string | 100% |  |
| `ruleId` | objectId | 100% |  |
| `score` | int | 100% |  |
| `status` | string | 100% | open |
| `updatedAt` | date | 100% | 2026-09-30 .. 2026-09-30 |

### emailsuppressions

0 documents.

_Empty collection._

### employeeprofiles

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `contactId` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-10 .. 2026-08-10 |
| `employeeId` | string | 100% |  |
| `employmentStatus` | string | 100% | probation |
| `organizationId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-08-10 .. 2026-08-10 |

### enrollments

0 documents.

_Empty collection._

### events

7 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `audience` | string | 100% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-09-07 |
| `createdBy` | objectId | 100% |  |
| `deletedAt` | date | 57% | 2026-08-15 .. 2026-08-18 |
| `endsAt` | date | 100% | 2026-08-15 .. 2026-09-07 |
| `organizationId` | objectId | 100% |  |
| `startsAt` | date | 100% | 2026-08-15 .. 2026-09-07 |
| `targetUserId` | objectId | 14% |  |
| `targetUserIds` | array | 0% |  |
| `title` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-09-07 |

### exchangeagencystats

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `acceptanceRatePct` | double | 100% |  |
| `acceptedProgressed` | int | 100% |  |
| `activeListings` | int | 100% |  |
| `avgDaysToClose` | double | 100% |  |
| `computedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `createdAt` | date | 100% | 2026-09-10 .. 2026-09-13 |
| `dealsLost` | int | 100% |  |
| `dealsWon` | int | 100% |  |
| `disputes` | int | 100% |  |
| `medianResponseHours` | double | 100% |  |
| `offlineLeakageRatePct` | int | 100% |  |
| `orgName` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `participatingSince` | date | 100% | 2026-09-14 .. 2026-09-22 |
| `publishedRequirements` | int | 100% |  |
| `requestsAccepted` | int | 100% |  |
| `requestsDeclined` | int | 100% |  |
| `requestsExpired` | int | 100% |  |
| `requestsRaised` | int | 100% |  |
| `requestsReceived` | int | 100% |  |
| `responseRatePct` | double | 100% |  |
| `updatedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `winRatePct` | int | 100% |  |
| `windowDays` | int | 100% |  |

### exchangedisputes

0 documents.

_Empty collection._

### exchangesettings

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `allowedOrganizationIds` | array | 0% |  |
| `autoDeclineAfterDays` | int | 100% |  |
| `autoPublish` | object | 100% |  |
| `autoPublish.filters` | object | 0% |  |
| `autoPublish.listings` | bool | 100% |  |
| `autoPublish.requirements` | bool | 100% |  |
| `blockedOrganizationIds` | array | 0% |  |
| `createdAt` | date | 100% | 2026-09-14 .. 2026-09-22 |
| `defaultOfferedSplitPct` | int | 100% |  |
| `directions` | array | 0% |  |
| `discloseAgencyName` | bool | 100% |  |
| `enabled` | bool | 100% |  |
| `maxOfferedSplitPct` | int | 100% |  |
| `minAcceptableSplitPct` | int | 100% |  |
| `networkMode` | string | 100% | open |
| `organizationId` | objectId | 100% |  |
| `partnerOrganizationIds` | array | 0% |  |
| `relatedOrganizationIds` | array | 0% |  |
| `revealPolicy` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-09-14 .. 2026-10-12 |
| `updatedBy` | objectId | 100% |  |

### failedleadimports

0 documents.

_Empty collection._

### failedlistingimports

0 documents.

_Empty collection._

### features

27 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-27 .. 2026-09-27 |
| `description` | string | 100% |  |
| `key` | string | 100% |  |
| `label` | string | 100% |  |
| `lockedDisplay` | string | 11% |  |
| `order` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-09-27 .. 2026-09-27 |

### feedpostreceipts

10 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-08-15 |
| `organizationId` | objectId | 100% |  |
| `postId` | objectId | 100% |  |
| `readAt` | date | 30% | 2026-08-15 .. 2026-08-15 |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-08-15 |
| `userId` | objectId | 100% |  |
| `viewedAt` | date | 100% | 2026-08-15 .. 2026-08-15 |

### feedposts

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attachments` | array | 33% |  |
| `attachments[]` | object | 33% |  |
| `attachments[].name` | string | 33% |  |
| `attachments[].url` | string | 33% |  |
| `audience` | object | 100% |  |
| `audience.mode` | string | 100% | hierarchy, targeted |
| `audience.userIds` | array | 33% |  |
| `audience.userIds[]` | objectId | 33% |  |
| `authorId` | objectId | 100% |  |
| `body` | string | 100% |  |
| `comments` | array | 33% |  |
| `comments[]` | object | 33% |  |
| `comments[]._id` | objectId | 33% |  |
| `comments[].createdAt` | date | 33% | 2026-08-15 .. 2026-08-15 |
| `comments[].parentId` | objectId | 33% |  |
| `comments[].status` | string | 33% | visible, pending |
| `comments[].text` | string | 33% |  |
| `comments[].userId` | objectId | 33% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-08-15 |
| `likedBy` | array | 0% |  |
| `organizationId` | objectId | 100% |  |
| `reactions` | array | 33% |  |
| `reactions[]` | object | 33% |  |
| `reactions[].type` | string | 33% | 👏, 👍, 🎉 |
| `reactions[].userIds` | array | 33% |  |
| `reactions[].userIds[]` | objectId | 33% |  |
| `searchText` | string | 100% |  |
| `title` | string | 100% |  |
| `type` | string | 100% | news |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-08-15 |

### fieldpolicies

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-11 .. 2026-09-11 |
| `defaultAccess` | string | 100% |  |
| `field` | string | 100% |  |
| `isSystem` | bool | 100% |  |
| `label` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `resource` | string | 100% | account, activity |
| `updatedAt` | date | 100% | 2026-09-11 .. 2026-09-11 |

### financeconnectorconfigs

0 documents.

_Empty collection._

### generateddocuments

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-24 .. 2026-10-01 |
| `documentTemplateId` | objectId | 100% |  |
| `fileKey` | string | 100% |  |
| `generatedBy` | objectId | 100% |  |
| `organizationId` | objectId | 100% |  |
| `outboundMessageIds` | array | 0% |  |
| `outputFormat` | string | 100% |  |
| `sourceObject` | string | 100% | User, CoBrokeAgreement |
| `sourceRecordId` | objectId | 100% |  |
| `status` | string | 50% | generated |
| `templateVersion` | int | 100% |  |

### genericformdatas

18 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2025-02-21 .. 2025-03-23 |
| `email` | string | 100% |  |
| `formData` | object | 100% |  |
| `formData.amenities` | array | 39% |  |
| `formData.amenities[]` | string | 39% |  |
| `formData.description` | string | 50% |  |
| `formData.details` | object | 100% |  |
| `formData.details.area` | string | 39% |  |
| `formData.details.bathrooms` | string | 56% |  |
| `formData.details.bedrooms` | string | 39% |  |
| `formData.listingType` | string | 100% | sale, rent |
| `formData.location` | string | 39% |  |
| `formData.price` | string | 39% |  |
| `formData.propertyType` | string | 100% | apartment, townhouse, villa |
| `formData.title` | string | 56% |  |
| `logs` | array | 100% |  |
| `logs[]` | object | 100% |  |
| `logs[]._id` | objectId | 100% |  |
| `logs[].action` | string | 100% | create |
| `logs[].description` | string | 100% |  |
| `logs[].timestamp` | date | 100% | 2025-02-21 .. 2025-03-23 |
| `name` | string | 100% |  |
| `phone` | string | 100% |  |
| `source` | string | 100% | property_listing_form |
| `status` | string | 100% | new |
| `submittedAt` | date | 100% | 2025-02-21 .. 2025-03-23 |
| `updatedAt` | date | 100% | 2025-02-21 .. 2025-03-23 |

### helpdesktickets

0 documents.

_Empty collection._

### holidays

5 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-12-06 |
| `createdBy` | objectId | 100% |  |
| `date` | date | 100% | 2026-08-12 .. 2026-12-06 |
| `deletedAt` | date | 20% | 2026-08-26 .. 2026-08-26 |
| `isRecurringAnnual` | bool | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-12-06 |
| `updatedBy` | objectId | 100% |  |
| `year` | int | 100% |  |

### hrservicerequests

36 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `amount` | int | 56% |  |
| `approvalImageUrl` | string | 8% |  |
| `approvalRequestId` | objectId | 100% |  |
| `attachments` | array | 19% |  |
| `attachments[]` | object | 19% |  |
| `attachments[].name` | string | 19% |  |
| `attachments[].uploadedAt` | date | 19% | 2026-08-18 .. 2026-08-19 |
| `attachments[].uploadedBy` | objectId | 19% |  |
| `attachments[].url` | string | 19% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-12-06 |
| `currency` | string | 100% | AED |
| `decidedAt` | date | 44% | 2026-08-15 .. 2026-09-08 |
| `description` | string | 22% |  |
| `documentNumber` | string | 100% |  |
| `documentTypeId` | objectId | 44% |  |
| `documentTypeSnapshot` | object | 44% |  |
| `documentTypeSnapshot.automation` | object | 44% |  |
| `documentTypeSnapshot.automation.autoGenerateOnApproval` | bool | 44% |  |
| `documentTypeSnapshot.name` | string | 44% |  |
| `documentTypeSnapshot.notificationSettings` | object | 44% |  |
| `documentTypeSnapshot.notificationSettings.notifyApprovers` | bool | 44% |  |
| `documentTypeSnapshot.notificationSettings.notifyRequester` | bool | 44% |  |
| `documentTypeSnapshot.notificationSettings.notifyWhenReady` | bool | 44% |  |
| `documentTypeSnapshot.requestForm` | object | 44% |  |
| `documentTypeSnapshot.requestForm.allowComments` | bool | 44% |  |
| `documentTypeSnapshot.requestForm.fields` | array | 0% |  |
| `documentTypeSnapshot.requestForm.requireAttachments` | bool | 44% |  |
| `documentTypeSnapshot.requestForm.requireEffectiveDate` | bool | 44% |  |
| `documentTypeSnapshot.requestWorkflow` | object | 44% |  |
| `documentTypeSnapshot.requestWorkflow.approvalMode` | string | 44% | sequential |
| `documentTypeSnapshot.requestWorkflow.approvalSteps` | array | 44% |  |
| `documentTypeSnapshot.requestWorkflow.approvalSteps[]` | object | 44% |  |
| `documentTypeSnapshot.requestWorkflow.enabled` | bool | 44% |  |
| `documentTypeSnapshot.templateMappings` | array | 6% |  |
| `documentTypeSnapshot.templateMappings[]` | object | 6% |  |
| `documentTypeSnapshot.templateMappings[].documentTemplateId` | objectId | 6% |  |
| `documentTypeSnapshot.templateMappings[].isDefault` | bool | 6% |  |
| `documentTypeSnapshot.templateMappings[].outputFormat` | string | 6% |  |
| `documentTypeSnapshot.templateMappings[].sourceObject` | string | 6% | Offer, User |
| `documentTypeSnapshot.templateMappings[].sourceRecordStrategy` | string | 6% | requester |
| `documentTypeSnapshot.templateSnapshot` | null/object | 6% |  |
| `documentTypeSnapshot.templateSnapshot.bodyHtml` | string | 6% |  |
| `documentTypeSnapshot.templateSnapshot.developerName` | string | 6% |  |
| `documentTypeSnapshot.templateSnapshot.documentTemplateId` | objectId | 6% |  |
| `documentTypeSnapshot.templateSnapshot.footerHtml` | string | 6% |  |
| `documentTypeSnapshot.templateSnapshot.headerHtml` | string | 6% |  |
| `documentTypeSnapshot.templateSnapshot.name` | string | 6% |  |
| `documentTypeSnapshot.templateSnapshot.outputFormat` | string | 6% |  |
| `documentTypeSnapshot.templateSnapshot.showPageNumbers` | bool | 6% |  |
| `documentTypeSnapshot.templateSnapshot.showQrPlaceholder` | bool | 6% |  |
| `documentTypeSnapshot.templateSnapshot.showSignaturePlaceholder` | bool | 6% |  |
| `documentTypeSnapshot.templateSnapshot.sourceObject` | string | 6% | Offer, User |
| `documentTypeSnapshot.templateSnapshot.sourceRecordStrategy` | string | 6% | requester |
| `documentTypeSnapshot.templateSnapshot.templateVersion` | int | 6% |  |
| `fulfilledAt` | date | 6% | 2026-08-17 .. 2026-08-18 |
| `fulfilledBy` | objectId | 6% |  |
| `fulfilledDocumentUrl` | string | 6% |  |
| `generatedDocumentId` | objectId | 3% |  |
| `generationJobId` | objectId | 3% |  |
| `history` | array | 100% |  |
| `history[]` | object | 100% |  |
| `history[].action` | string | 100% |  |
| `history[].createdAt` | date | 100% | 2026-08-15 .. 2026-12-06 |
| `history[].newStatus` | string | 100% | pending, approved, cancelled, rejected, fulfilled, generating, generated |
| `history[].previousStatus` | string | 50% | pending, approved, generating |
| `history[].userId` | objectId | 100% |  |
| `letterType` | string | 44% | tttttt, Pay slip, letter, Compensation letter, Monthly salary slip, Document 1 |
| `organizationId` | objectId | 100% |  |
| `requestData` | object | 19% |  |
| `requestData.effectiveDate` | string | 19% |  |
| `status` | string | 100% | pending, approved, cancelled, rejected, fulfilled, generated |
| `type` | string | 100% | expense, letter |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-12-06 |
| `userId` | objectId | 100% |  |

### icmawards

0 documents.

_Empty collection._

### icmbiattainmentsnapshots

0 documents.

_Empty collection._

### icmbiexportartifacts

0 documents.

_Empty collection._

### icmbiexportchunks

0 documents.

_Empty collection._

### icmcalculationbatches

0 documents.

_Empty collection._

### icmcalculationjobs

20 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attempts` | int | 100% |  |
| `calculationRunId` | objectId | 85% |  |
| `completedAt` | date | 100% | 2026-10-01 .. 2026-11-15 |
| `createdAt` | date | 100% | 2026-10-01 .. 2026-11-15 |
| `effectiveAt` | date | 100% | 2026-01-15 .. 2026-11-15 |
| `error` | string | 15% |  |
| `organizationId` | objectId | 100% |  |
| `requestKey` | string | 100% |  |
| `requestedBy` | objectId | 100% |  |
| `salesOrderId` | objectId | 100% |  |
| `status` | string | 100% | completed, failed |
| `updatedAt` | date | 100% | 2026-10-01 .. 2026-11-15 |

### icmcalculationruns

20 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `completedAt` | date | 100% | 2026-10-01 .. 2026-11-15 |
| `createdAt` | date | 100% | 2026-10-01 .. 2026-11-15 |
| `effectiveAt` | date | 100% | 2026-01-15 .. 2026-11-15 |
| `engineContext` | object | 85% |  |
| `engineContext.allocationParticipants` | array | 85% |  |
| `engineContext.allocationParticipants[]` | object | 85% |  |
| `engineContext.allocationParticipants[].order` | int | 85% |  |
| `engineContext.allocationParticipants[].role` | string | 85% | Team Member, Selling Agent, CX26 National Manager, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 Branch Manager |
| `engineContext.allocationParticipants[].sharePct` | int | 80% |  |
| `engineContext.allocationParticipants[].userId` | string | 85% |  |
| `engineContext.assigneeId` | string | 85% |  |
| `engineContext.coBrokeAgreement` | object | 5% |  |
| `engineContext.coBrokeAgreement.id` | string | 5% |  |
| `engineContext.coBrokeAgreement.version` | int | 5% |  |
| `engineContext.coBrokeSplitPct` | int | 5% |  |
| `engineContext.incentiveConfig` | null | 0% |  |
| `engineContext.managerChains` | object | 30% |  |
| `engineContext.managerChains.6a3abc656d9551d8fafe89fb` | array | 0% |  |
| `engineContext.managerChains.6ade211f8e0a5c4b350991d3` | array | 5% |  |
| `engineContext.managerChains.6ade211f8e0a5c4b350991d3[]` | object | 5% |  |
| `engineContext.managerChains.6ade218477f9a1cbc23f53f6` | array | 10% |  |
| `engineContext.managerChains.6ade218477f9a1cbc23f53f6[]` | object | 10% |  |
| `engineContext.managerChains.6ade222c77f9a1cbc23f6368` | array | 15% |  |
| `engineContext.managerChains.6ade222c77f9a1cbc23f6368[]` | object | 15% |  |
| `engineContext.managerChains.6ade23098e0a5c4b3509bc02` | array | 5% |  |
| `engineContext.managerChains.6ade23098e0a5c4b3509bc02[]` | object | 5% |  |
| `engineContext.participantPlans` | array | 85% |  |
| `engineContext.participantPlans[]` | object | 85% |  |
| `engineContext.participantPlans[].fxSnapshot` | object | 85% |  |
| `engineContext.participantPlans[].managerId` | string/null | 65% |  |
| `engineContext.participantPlans[].orderSnapshot` | object | 85% |  |
| `engineContext.participantPlans[].participant` | object | 85% |  |
| `engineContext.participantPlans[].plan` | object | 85% |  |
| `engineContext.participantPlans[].rules` | array | 85% |  |
| `engineContext.participantPlans[].rules[]` | object | 85% |  |
| `engineContext.participants` | array | 85% |  |
| `engineContext.participants[]` | object | 85% |  |
| `engineContext.participants[].order` | int | 85% |  |
| `engineContext.participants[].role` | string | 85% |  |
| `engineContext.participants[].sharePct` | int | 75% |  |
| `engineContext.participants[].userId` | string | 85% |  |
| `engineContext.primaryParticipants` | array | 85% |  |
| `engineContext.primaryParticipants[]` | object | 85% |  |
| `engineContext.primaryParticipants[].order` | int | 85% |  |
| `engineContext.primaryParticipants[].role` | string | 85% | Team Member, Selling Agent, CX26 National Manager, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 Branch Manager, Listing Agent |
| `engineContext.primaryParticipants[].sharePct` | int | 75% |  |
| `engineContext.primaryParticipants[].userId` | string | 85% |  |
| `engineContext.splitSource` | string | 85% | Opportunity team, Historical split, Primary agent |
| `engineContext.splitTemplate` | null | 0% |  |
| `engineContext.version` | int | 85% |  |
| `error` | string | 15% |  |
| `jobId` | objectId | 100% |  |
| `organizationId` | objectId | 100% |  |
| `result` | object | 85% |  |
| `result.adjustmentCount` | int | 85% |  |
| `result.agencyGrossMinor` | int | 85% |  |
| `result.allocations` | array | 85% |  |
| `result.allocations[]` | object | 85% |  |
| `result.allocations[].amountMinor` | int | 85% |  |
| `result.allocations[].currency` | string | 85% | AED |
| `result.allocations[].payeeId` | string | 85% |  |
| `result.allocations[].payeeType` | string | 85% | user |
| `result.allocations[].residualMinor` | int | 85% |  |
| `result.allocations[].role` | string | 85% | Team Member, Selling Agent, manager_override, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 National Manager, CX26 Branch Manager |
| `result.allocations[].ruleId` | string | 85% |  |
| `result.approvalRoutingCompletedAt` | date | 85% | 2026-10-13 .. 2026-11-15 |
| `result.attainment` | array | 85% |  |
| `result.attainment[]` | object | 85% |  |
| `result.attainment[].currency` | string | 85% | AED |
| `result.attainment[].salesPeriods` | array | 0% |  |
| `result.attainment[].userId` | string | 85% |  |
| `result.currency` | string | 85% | AED |
| `result.evaluatedRuleCount` | int | 85% |  |
| `result.incentiveAwardGroups` | array | 0% |  |
| `result.lockedLines` | array | 0% |  |
| `result.matchedRuleCount` | int | 85% |  |
| `result.pendingTransactions` | array | 85% |  |
| `result.pendingTransactions[]` | object | 85% |  |
| `result.pendingTransactions[].allocationTrace` | object | 85% |  |
| `result.pendingTransactions[].amountMinor` | int | 85% |  |
| `result.pendingTransactions[].basisAmount` | int/double | 85% |  |
| `result.pendingTransactions[].calculationField` | string | 85% |  |
| `result.pendingTransactions[].currency` | string | 85% | AED |
| `result.pendingTransactions[].deductionMinor` | int | 85% |  |
| `result.pendingTransactions[].earnedAt` | date | 85% | 2026-01-15 .. 2026-11-15 |
| `result.pendingTransactions[].fxSnapshot` | object | 85% |  |
| `result.pendingTransactions[].grossMinor` | int | 85% |  |
| `result.pendingTransactions[].kind` | string | 85% | base, flat, manager_override |
| `result.pendingTransactions[].lineKey` | string | 85% |  |
| `result.pendingTransactions[].moneyScale` | string | 85% |  |
| `result.pendingTransactions[].netMinor` | int | 85% |  |
| `result.pendingTransactions[].participantRole` | string | 85% | Selling Agent, Team Member, Manager, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 National Manager, CX26 Branch Manager |
| `result.pendingTransactions[].payableAt` | date | 85% | 2026-01-31 .. 2026-11-15 |
| `result.pendingTransactions[].payeeId` | string | 85% |  |
| `result.pendingTransactions[].payeeType` | string | 85% | user |
| `result.pendingTransactions[].period` | string | 85% | 2026-11, 2026-01, 2026-10 |
| `result.pendingTransactions[].planSnapshot` | object | 85% |  |
| `result.pendingTransactions[].rate` | double/int | 85% |  |
| `result.pendingTransactions[].retainedUntil` | date | 85% | 2033-01-15 .. 2033-11-15 |
| `result.pendingTransactions[].ruleId` | string | 85% |  |
| `result.pendingTransactions[].ruleTrace` | array | 85% |  |
| `result.pendingTransactions[].ruleTrace[]` | object | 85% |  |
| `result.pendingTransactions[].ruleVersion` | int | 85% |  |
| `result.pendingTransactions[].sourceSnapshot` | object | 85% |  |
| `result.plan` | array | 85% |  |
| `result.planRetention` | array | 85% |  |
| `result.planRetention[]` | object | 85% |  |
| `result.planRetention[].libraryRules` | array | 70% |  |
| `result.planRetention[].libraryRules[]` | object | 70% |  |
| `result.planRetention[].planVersionId` | string | 85% |  |
| `result.planRetention[].ruleIds` | array | 85% |  |
| `result.planRetention[].ruleIds[]` | string | 85% |  |
| `result.plan[]` | object | 85% |  |
| `result.plan[].code` | string | 85% |  |
| `result.plan[].planId` | string | 85% |  |
| `result.plan[].planVersionId` | string | 85% |  |
| `result.plan[].role` | string | 85% |  |
| `result.plan[].userId` | string | 85% |  |
| `result.plan[].version` | int | 85% |  |
| `result.poolAllocation` | array | 70% |  |
| `result.poolAllocation[]` | object | 70% |  |
| `result.poolAllocation[].amountMinor` | int | 70% |  |
| `result.poolAllocation[].currency` | string | 70% | AED |
| `result.poolAllocation[].exactMinorUnits` | object | 70% |  |
| `result.poolAllocation[].payeeId` | string | 70% |  |
| `result.poolAllocation[].role` | string | 70% | Selling Agent, Team Member, CX26 National Manager, CX26 Regional Manager, CX26 Area Manager, CX26 District Manager, CX26 Branch Manager |
| `result.poolMinor` | int | 85% |  |
| `result.previousActiveRunId` | null | 0% |  |
| `result.ruleRetention` | array | 85% |  |
| `result.ruleRetention[]` | string | 85% |  |
| `result.ruleTrace` | array | 85% |  |
| `result.ruleTrace[]` | object | 85% |  |
| `result.ruleTrace[].basis` | string | 85% |  |
| `result.ruleTrace[].basisAmount` | int/double | 85% |  |
| `result.ruleTrace[].basisMinorUnits` | int | 85% |  |
| `result.ruleTrace[].currency` | string | 85% | AED |
| `result.ruleTrace[].estimatedAmount` | int/double | 85% |  |
| `result.ruleTrace[].estimatedMinorUnits` | int | 85% |  |
| `result.ruleTrace[].exactMinorUnits` | object | 85% |  |
| `result.ruleTrace[].matched` | bool | 85% |  |
| `result.ruleTrace[].name` | string | 85% |  |
| `result.ruleTrace[].participantRole` | string | 85% | Selling Agent, Team Member, CX26 National Manager, CX26 Regional Manager, CX26 Area Manager |
| `result.ruleTrace[].payeeId` | string | 85% |  |
| `result.ruleTrace[].planName` | string | 85% |  |
| `result.ruleTrace[].planVersion` | int | 85% |  |
| `result.ruleTrace[].priority` | int | 85% |  |
| `result.ruleTrace[].rateApplied` | double/int | 85% |  |
| `result.ruleTrace[].ruleId` | string | 85% |  |
| `result.ruleTrace[].status` | string | 85% | matched, not_matched, stopped, target_not_met |
| `result.ruleTrace[].targetGate` | object | 10% |  |
| `result.ruleTrace[].trace` | object | 85% |  |
| `result.setupSource` | string | 45% | current |
| `result.sourceCommissionMinor` | int | 85% |  |
| `result.status` | string | 85% | completed |
| `result.supersededLineKeys` | array | 0% |  |
| `result.transactionCount` | int | 85% |  |
| `result.unfilledPositions` | array | 20% |  |
| `result.unfilledPositions[]` | object | 20% |  |
| `result.unfilledPositions[].hierarchyNodeId` | string | 15% |  |
| `result.unfilledPositions[].planName` | string | 20% |  |
| `result.unfilledPositions[].reason` | string | 20% |  |
| `result.unfilledPositions[].ruleId` | string | 15% |  |
| `result.unfilledPositions[].ruleName` | string | 15% |  |
| `result.unfilledPositions[].sourceRole` | string | 20% | Sales Manager, Team Member, Selling Agent, Listing Agent |
| `result.unfilledPositions[].sourceUserId` | string | 20% | 6ade211f8e0a5c4b350991d3, 6ade222c77f9a1cbc23f6368, 6ade23098e0a5c4b3509bc02, 6ade218477f9a1cbc23f53f6 |
| `result.unfilledPositions[].value` | int | 15% |  |
| `salesOrderId` | objectId | 100% |  |
| `sourceSnapshot` | object | 85% |  |
| `sourceSnapshot.agencyGrossSourceExactMinorUnits` | object | 85% |  |
| `sourceSnapshot.agencyGrossSourceExactMinorUnits.denominator` | string | 85% |  |
| `sourceSnapshot.agencyGrossSourceExactMinorUnits.numerator` | string | 85% |  |
| `sourceSnapshot.agencyGrossSourceMinor` | int | 85% |  |
| `sourceSnapshot.coBrokeAgreementId` | string | 5% |  |
| `sourceSnapshot.coBrokeAgreementVersion` | int | 5% |  |
| `sourceSnapshot.coBrokeSplitPct` | int | 5% |  |
| `sourceSnapshot.commissionBasis` | string | 85% |  |
| `sourceSnapshot.commissionEligibleAt` | date | 85% | 2026-01-15 .. 2026-11-15 |
| `sourceSnapshot.documents` | array | 65% |  |
| `sourceSnapshot.documents[]` | object | 65% |  |
| `sourceSnapshot.documents[].createdAt` | date | 65% | 2026-10-12 .. 2026-11-13 |
| `sourceSnapshot.documents[].documentType` | string | 65% | listing_agreement, signed_mou, booking_form, id_passport, payment_proof |
| `sourceSnapshot.documents[].fileKey` | string | 65% |  |
| `sourceSnapshot.documents[].recordFileId` | string | 65% |  |
| `sourceSnapshot.documents[].retainedUntil` | date | 65% | 2033-01-15 .. 2033-11-13 |
| `sourceSnapshot.documents[].sourceObject` | string | 65% | SalesOrder |
| `sourceSnapshot.documents[].sourceRecordId` | string | 65% |  |
| `sourceSnapshot.effectiveAt` | date | 85% | 2026-01-15 .. 2026-11-15 |
| `sourceSnapshot.listedByAgencyId` | string | 85% |  |
| `sourceSnapshot.listingAgentId` | string | 5% |  |
| `sourceSnapshot.market` | string | 85% | secondary, primary, rental |
| `sourceSnapshot.opportunityId` | string | 85% |  |
| `sourceSnapshot.opportunitySource` | string | 85% | crm, dealmatcher |
| `sourceSnapshot.participants` | array | 85% |  |
| `sourceSnapshot.participants[]` | object | 85% |  |
| `sourceSnapshot.participants[].role` | string | 85% |  |
| `sourceSnapshot.participants[].userId` | string | 85% |  |
| `sourceSnapshot.price` | int | 85% |  |
| `sourceSnapshot.regulatoryReferences` | object | 5% |  |
| `sourceSnapshot.regulatoryReferences.dldReference` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.offPlanRegistrationNumber` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.reraPermitNumber` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.titleDeedNumber` | string | 0% |  |
| `sourceSnapshot.regulatoryReferences.vatRegistrationNumber` | string | 0% |  |
| `sourceSnapshot.retainedUntil` | date | 85% | 2033-01-15 .. 2033-11-15 |
| `sourceSnapshot.salesOrderDate` | date | 85% | 2026-01-15 .. 2026-11-15 |
| `sourceSnapshot.salesOrderId` | string | 85% |  |
| `sourceSnapshot.sellingAgentId` | string | 55% |  |
| `sourceSnapshot.sourceCommissionAmount` | int/double | 85% |  |
| `sourceSnapshot.sourceCommissionMinor` | int | 85% |  |
| `sourceSnapshot.sourceCommissionRatePct` | int/double | 85% |  |
| `sourceSnapshot.sourceCommissionRateSource` | string | 85% | secondary_agreed_percent, primary_agreed_percent, rental_agreed_percent |
| `sourceSnapshot.sourceCurrency` | string | 85% | AED |
| `sourceSnapshot.totalPrice` | int/double | 85% |  |
| `startedAt` | date | 100% | 2026-10-01 .. 2026-11-15 |
| `status` | string | 100% | completed, failed |
| `updatedAt` | date | 100% | 2026-10-01 .. 2026-11-15 |

### icmdisputes

0 documents.

_Empty collection._

### icmevidences

54 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `kind` | string | 100% | documents, payment |
| `organizationId` | objectId | 100% |  |
| `recordFileId` | objectId | 100% |  |
| `recordedAt` | date | 100% | 2026-10-13 .. 2026-11-27 |
| `recordedBy` | objectId | 100% |  |
| `reference` | string | 100% |  |
| `salesOrderId` | objectId | 100% |  |

### icmexternalmetricdefinitions

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `key` | string | 100% |  |
| `label` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `unit` | string | 100% | calls |
| `updatedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |

### icmexternalmetrics

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `importedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `importedBy` | objectId | 100% |  |
| `metricKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `payeeId` | objectId | 100% |  |
| `period` | string | 100% | 2026-11 |
| `source` | string | 100% | csv |
| `unit` | string | 100% | calls |
| `updatedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `value` | int | 100% |  |

### icmincentiveconfigs

0 documents.

_Empty collection._

### icminteragencybalances

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `agreementVersion` | int | 100% |  |
| `amountMinor` | int | 100% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-11-13 |
| `currency` | string | 100% | AED |
| `direction` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `salesOrderId` | objectId | 100% |  |
| `settlementId` | objectId | 100% |  |
| `status` | string | 100% | disputed |
| `updatedAt` | date | 100% | 2026-11-22 .. 2026-11-30 |

### icmperiodcloseruns

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `blocked` | array | 0% |  |
| `counts` | object | 100% |  |
| `counts.blocked` | int | 100% |  |
| `counts.lines` | int | 100% |  |
| `counts.payees` | int | 100% |  |
| `counts.unchanged` | int | 100% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `durationMs` | int | 100% |  |
| `failures` | array | 0% |  |
| `finishedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `lines` | array | 0% |  |
| `organizationId` | objectId | 100% |  |
| `period` | string | 100% | 2026-11 |
| `startedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `startedBy` | objectId | 100% |  |
| `status` | string | 100% | completed |
| `updatedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |

### icmperiodcredits

0 documents.

_Empty collection._

### icmperiods

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `closeRunId` | objectId | 100% |  |
| `closedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `closedBy` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `organizationId` | objectId | 100% |  |
| `period` | string | 100% | 2026-11 |
| `reason` | string | 100% |  |
| `reopenedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |
| `reopenedBy` | objectId | 100% |  |
| `status` | string | 100% | open |
| `updatedAt` | date | 100% | 2026-11-12 .. 2026-11-12 |

### icmreleaseevents

4 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `amountMinor` | int | 100% |  |
| `createdAt` | date | 100% | 2026-11-13 .. 2026-11-13 |
| `currency` | string | 100% | AED |
| `installmentKey` | string | 100% |  |
| `kind` | string | 100% | release |
| `moneyScale` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `payeeId` | objectId | 100% |  |
| `payeeType` | string | 100% | user |
| `period` | string | 100% | 2026-11 |
| `releasedAfterMinor` | int | 100% |  |
| `salesOrderId` | objectId | 100% |  |
| `sequence` | int | 100% |  |
| `transactionId` | objectId | 100% |  |

### icmsettlementconfigs

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `approvalThresholdMinor` | int | 100% |  |
| `bankCsv` | object | 100% |  |
| `bankCsv.delimiter` | string | 100% |  |
| `bankCsv.format` | string | 100% |  |
| `bankCsv.includeBeneficiary` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-10-09 .. 2026-11-12 |
| `deductions` | array | 50% |  |
| `deductions[]` | object | 50% |  |
| `deductions[].active` | bool | 50% |  |
| `deductions[].basis` | string | 50% |  |
| `deductions[].calculation` | string | 50% |  |
| `deductions[].criteria` | object | 50% |  |
| `deductions[].criteria.market` | array | 0% |  |
| `deductions[].criteria.payeeType` | array | 0% |  |
| `deductions[].criteria.transactionKind` | array | 0% |  |
| `deductions[].kind` | string | 50% | admin |
| `deductions[].participantRoles` | array | 0% |  |
| `deductions[].ratePercent` | int | 50% |  |
| `deductions[].reasonCode` | string | 50% |  |
| `disputeAssigneeId` | objectId | 50% |  |
| `disputeEscalationHours` | int | 100% |  |
| `disputeReasonCodes` | array | 100% |  |
| `disputeReasonCodes[]` | string | 100% |  |
| `disputeSlaHours` | int | 100% |  |
| `holdCommissionOnCoBrokeDispute` | bool | 50% |  |
| `holdUnpaidBuyerInstallments` | bool | 100% |  |
| `lineApproval` | object | 50% |  |
| `lineApproval.mode` | string | 50% | threshold |
| `milestoneRelease` | object | 50% |  |
| `milestoneRelease.enabled` | bool | 50% |  |
| `milestoneRelease.includeSecondary` | bool | 50% |  |
| `oracle` | object | 0% |  |
| `organizationId` | objectId | 100% |  |
| `planSignOff` | string | 50% |  |
| `recoveryWindowDays` | int | 100% |  |
| `requireSignedAgreement` | bool | 100% |  |
| `requireSignedFormA` | bool | 100% |  |
| `requireTitleDeed` | bool | 100% |  |
| `requiredEvidence` | array | 0% |  |
| `sourcePolicies` | array | 0% |  |
| `statementDelivery` | object | 50% |  |
| `statementDelivery.whatsappNotice` | bool | 50% |  |
| `testDealTriedAt` | date | 100% | 2026-11-12 .. 2026-11-25 |
| `updatedAt` | date | 100% | 2026-11-13 .. 2026-11-25 |
| `updatedBy` | objectId | 100% |  |
| `vatRatePercent` | int | 100% |  |
| `vatTreatment` | string | 100% |  |

### icmsplittemplates

0 documents.

_Empty collection._

### idempotencyrecords

0 documents.

_Empty collection._

### issuecounters

13 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | string | 100% |  |
| `seq` | int | 100% |  |

### issues

5 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attachment` | array | 20% |  |
| `attachment[]` | object | 20% |  |
| `attachment[].file` | string | 20% |  |
| `case` | string | 100% |  |
| `category` | string | 100% | General Query, Billing |
| `createdAt` | date | 100% | 2025-12-31 .. 2026-05-26 |
| `description` | string | 100% |  |
| `phone` | string | 80% |  |
| `resolution` | string | 0% |  |
| `status` | string | 100% | New, Resolved |
| `subject` | string | 100% |  |
| `updatedAt` | date | 100% | 2025-12-31 .. 2026-05-26 |
| `user` | array | 80% |  |
| `user[]` | object | 80% |  |
| `user[]._id` | objectId | 80% |  |
| `user[].email` | string | 80% |  |
| `user[].name` | string | 80% |  |

### joblocks

101 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `acquiredAt` | date | 100% | 2026-10-18 .. 2026-12-09 |
| `createdAt` | date | 100% | 2026-09-08 .. 2026-12-08 |
| `expiresAt` | date | 100% | 2026-10-18 .. 2026-12-09 |
| `holder` | string | 100% |  |
| `name` | string | 100% |  |
| `runs` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-10-18 .. 2026-12-09 |

### kpibrackets

0 documents.

_Empty collection._

### landingguides

0 documents.

_Empty collection._

### landingredirects

0 documents.

_Empty collection._

### landingsettings

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `bootstrapDoneAt` | date | 100% | 2026-10-12 .. 2026-10-12 |
| `createdAt` | date | 100% | 2026-10-12 .. 2026-10-12 |
| `holdDropPct` | null | 0% |  |
| `key` | string | 100% |  |
| `lastRun` | object | 100% |  |
| `lastRun.bootstrap` | bool | 100% |  |
| `lastRun.byEmirate` | object | 100% |  |
| `lastRun.byEmirate.dubai` | object | 100% |  |
| `lastRun.byEmirate.hub` | object | 100% |  |
| `lastRun.changed` | int | 100% |  |
| `lastRun.counts` | object | 100% |  |
| `lastRun.counts.grace` | int | 100% |  |
| `lastRun.counts.live` | int | 100% |  |
| `lastRun.counts.retired` | int | 100% |  |
| `lastRun.counts.waiting` | int | 100% |  |
| `lastRun.dataBlock` | object | 100% |  |
| `lastRun.dataBlock.built` | int | 100% |  |
| `lastRun.dataBlock.dldCalls` | int | 100% |  |
| `lastRun.dataBlock.dldCallsUpperBound` | int | 100% |  |
| `lastRun.dataBlock.dldFailed` | int | 100% |  |
| `lastRun.dataBlock.dldKeys` | int | 100% |  |
| `lastRun.dataBlock.skippedForBudget` | int | 100% |  |
| `lastRun.dataBlock.withDld` | int | 100% |  |
| `lastRun.day` | string | 100% |  |
| `lastRun.dryRun` | bool | 100% |  |
| `lastRun.finishedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `lastRun.indexNow` | object | 100% |  |
| `lastRun.indexNow.sent` | int | 100% |  |
| `lastRun.indexable` | int | 100% |  |
| `lastRun.merges` | int | 100% |  |
| `lastRun.ms` | int | 100% |  |
| `lastRun.nearby` | object | 100% |  |
| `lastRun.nearby.communitiesLinked` | int | 100% |  |
| `lastRun.nearby.links` | int | 100% |  |
| `lastRun.nearby.nodesWithCentroid` | int | 100% |  |
| `lastRun.nearby.updated` | int | 100% |  |
| `lastRun.pages` | int | 100% |  |
| `lastRun.redirects` | object | 100% |  |
| `lastRun.redirects.removed` | int | 100% |  |
| `lastRun.redirects.rewritten` | int | 100% |  |
| `lastRun.redirects.written` | int | 100% |  |
| `lastRun.rules` | object | 100% |  |
| `lastRun.rules.graceDays` | int | 100% |  |
| `lastRun.rules.liveMin` | int | 100% |  |
| `lastRun.rules.liveNights` | int | 100% |  |
| `lastRun.rules.trackMin` | int | 100% |  |
| `lastRun.startedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `lastRun.transitions` | object | 100% |  |
| `lastRun.transitions.newPages` | int | 100% |  |
| `lastRun.transitions.removed` | int | 100% |  |
| `lastRun.transitions.toGrace` | int | 100% |  |
| `lastRun.transitions.toLive` | int | 100% |  |
| `lastRun.transitions.toRetired` | int | 100% |  |
| `lastRun.trigger` | string | 100% |  |
| `lastRunReports` | array | 100% |  |
| `lastRunReports[]` | object | 100% |  |
| `lastRunReports[].bootstrap` | bool | 100% |  |
| `lastRunReports[].byEmirate` | object | 100% |  |
| `lastRunReports[].byEmirate.dubai` | object | 100% |  |
| `lastRunReports[].byEmirate.hub` | object | 100% |  |
| `lastRunReports[].changed` | int | 100% |  |
| `lastRunReports[].counts` | object | 100% |  |
| `lastRunReports[].counts.grace` | int | 100% |  |
| `lastRunReports[].counts.live` | int | 100% |  |
| `lastRunReports[].counts.retired` | int | 100% |  |
| `lastRunReports[].counts.waiting` | int | 100% |  |
| `lastRunReports[].dataBlock` | object | 100% |  |
| `lastRunReports[].dataBlock.built` | int | 100% |  |
| `lastRunReports[].dataBlock.dldCalls` | int | 100% |  |
| `lastRunReports[].dataBlock.dldCallsUpperBound` | int | 100% |  |
| `lastRunReports[].dataBlock.dldFailed` | int | 100% |  |
| `lastRunReports[].dataBlock.dldKeys` | int | 100% |  |
| `lastRunReports[].dataBlock.skippedForBudget` | int | 100% |  |
| `lastRunReports[].dataBlock.withDld` | int | 100% |  |
| `lastRunReports[].day` | string | 100% |  |
| `lastRunReports[].dryRun` | bool | 100% |  |
| `lastRunReports[].finishedAt` | date | 100% | 2026-11-21 .. 2026-12-01 |
| `lastRunReports[].indexNow` | object | 100% |  |
| `lastRunReports[].indexNow.sent` | int | 100% |  |
| `lastRunReports[].indexable` | int | 100% |  |
| `lastRunReports[].merges` | int | 100% |  |
| `lastRunReports[].ms` | int | 100% |  |
| `lastRunReports[].nearby` | object | 100% |  |
| `lastRunReports[].nearby.communitiesLinked` | int | 100% |  |
| `lastRunReports[].nearby.links` | int | 100% |  |
| `lastRunReports[].nearby.nodesWithCentroid` | int | 100% |  |
| `lastRunReports[].nearby.updated` | int | 100% |  |
| `lastRunReports[].pages` | int | 100% |  |
| `lastRunReports[].redirects` | object | 100% |  |
| `lastRunReports[].redirects.removed` | int | 100% |  |
| `lastRunReports[].redirects.rewritten` | int | 100% |  |
| `lastRunReports[].redirects.written` | int | 100% |  |
| `lastRunReports[].rules` | object | 100% |  |
| `lastRunReports[].rules.graceDays` | int | 100% |  |
| `lastRunReports[].rules.liveMin` | int | 100% |  |
| `lastRunReports[].rules.liveNights` | int | 100% |  |
| `lastRunReports[].rules.trackMin` | int | 100% |  |
| `lastRunReports[].startedAt` | date | 100% | 2026-11-21 .. 2026-12-01 |
| `lastRunReports[].transitions` | object | 100% |  |
| `lastRunReports[].transitions.newPages` | int | 100% |  |
| `lastRunReports[].transitions.removed` | int | 100% |  |
| `lastRunReports[].transitions.toGrace` | int | 100% |  |
| `lastRunReports[].transitions.toLive` | int | 100% |  |
| `lastRunReports[].transitions.toRetired` | int | 100% |  |
| `lastRunReports[].trigger` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-12-09 .. 2026-12-09 |
| `wave` | int | 100% |  |

### leavebalances

10 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-12-07 |
| `entitled` | int | 100% |  |
| `leaveTypeId` | objectId | 100% |  |
| `organizationId` | objectId | 100% |  |
| `pending` | int/double | 100% |  |
| `taken` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-08-18 .. 2026-12-07 |
| `userId` | objectId | 100% |  |
| `year` | int | 100% |  |

### leaverequests

18 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `approvalRequestId` | objectId | 94% |  |
| `createdAt` | date | 100% | 2026-08-15 .. 2026-12-07 |
| `days` | int/double | 100% |  |
| `decidedAt` | date | 72% | 2026-08-15 .. 2026-12-06 |
| `from` | date | 100% | 2026-08-12 .. 2026-12-07 |
| `halfDay` | bool | 100% |  |
| `leaveTypeId` | objectId | 100% |  |
| `organizationId` | objectId | 100% |  |
| `reason` | string | 11% |  |
| `status` | string | 100% | approved, pending, cancelled, rejected |
| `to` | date | 100% | 2026-08-13 .. 2026-12-07 |
| `updatedAt` | date | 100% | 2026-08-15 .. 2026-12-07 |
| `userId` | objectId | 100% |  |

### listingfeedsessions

0 documents.

_Empty collection._

### listingfeedsynclogs

0 documents.

_Empty collection._

### listingimportconnectors

0 documents.

_Empty collection._

### listingimporttemplates

0 documents.

_Empty collection._

### matchjobs

0 documents.

_Empty collection._

### mediaassets

345 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-17 .. 2026-11-27 |
| `folder` | string | 100% |  |
| `key` | string | 100% |  |
| `organizationId` | objectId | 96% |  |
| `source` | string | 100% | upload |
| `updatedAt` | date | 100% | 2026-08-17 .. 2026-11-27 |
| `uploadedBy` | objectId | 100% |  |

### mediacopies

0 documents.

_Empty collection._

### notes

0 documents.

_Empty collection._

### notificationpreferences

7 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `channels` | array | 100% |  |
| `channels[]` | string | 100% | in_app, email |
| `createdAt` | date | 100% | 2026-07-09 .. 2026-10-08 |
| `eventType` | string | 100% | offer_message, lead_assigned, deal_approval_decided, task_due, offer_status, offer_created, listing_autorenew_failed |
| `organizationId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-10-07 .. 2026-12-01 |
| `userId` | null/objectId | 14% |  |

### objectcustomfields

10 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `autoNumber` | object | 10% |  |
| `autoNumber.format` | string | 10% |  |
| `autoNumber.startAt` | int | 10% |  |
| `createdAt` | date | 100% | 2026-09-19 .. 2026-11-12 |
| `createdBy` | objectId | 100% |  |
| `decimals` | int | 20% |  |
| `deletedAt` | null/date | 70% | 2026-11-13 .. 2026-11-13 |
| `fieldType` | string | 100% | currency, percent, formula, text, lookup, picklist, autonumber |
| `formula` | object | 20% |  |
| `formula.expression` | string | 20% |  |
| `formula.returnType` | string | 20% | currency |
| `helpText` | string | 0% |  |
| `isActive` | bool | 100% |  |
| `isMergeable` | bool | 80% |  |
| `isPublic` | bool | 100% |  |
| `isSearchable` | bool | 100% |  |
| `key` | string | 100% |  |
| `label` | string | 100% |  |
| `lookup` | object | 10% |  |
| `lookup.targetObjectKey` | string | 10% |  |
| `max` | int | 10% |  |
| `objectKey` | string | 100% |  |
| `options` | array | 10% |  |
| `options[]` | object | 10% |  |
| `options[].isActive` | bool | 10% |  |
| `options[].label` | string | 10% |  |
| `options[].value` | string | 10% |  |
| `organizationId` | objectId | 100% |  |
| `required` | bool | 100% |  |
| `sortOrder` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-09-19 .. 2026-11-13 |
| `updatedBy` | objectId | 100% |  |
| `validations` | array | 0% |  |

### objectmetadataoverrides

0 documents.

_Empty collection._

### outboundjobs

0 documents.

_Empty collection._

### packageinstalls

0 documents.

_Empty collection._

### packages

0 documents.

_Empty collection._

### partnerinvitations

0 documents.

_Empty collection._

### partnerratelimits

0 documents.

_Empty collection._

### payrolljobs

0 documents.

_Empty collection._

### payrolloperationitems

0 documents.

_Empty collection._

### payrolloperations

0 documents.

_Empty collection._

### payrollruns

0 documents.

_Empty collection._

### performancereviews

0 documents.

_Empty collection._

### permissions

271 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-06-19 .. 2026-12-07 |
| `description` | string | 100% |  |
| `isSystem` | bool | 100% |  |
| `key` | string | 100% |  |
| `label` | string | 100% |  |
| `module` | string | 100% |  |
| `tenantGrantable` | bool | 100% |  |
| `updatedAt` | date | 100% | 2026-12-07 .. 2026-12-07 |

### permissionsets

18 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 83% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-06-19 .. 2026-12-03 |
| `createdBy` | objectId | 22% |  |
| `description` | string | 94% |  |
| `fieldGrants` | array | 0% |  |
| `isSystem` | bool | 100% |  |
| `label` | string | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | null/objectId | 22% |  |
| `permissions` | array | 100% |  |
| `permissions[]` | object | 100% |  |
| `permissions[].key` | string | 100% |  |
| `permissions[].modifyAll` | bool | 94% |  |
| `permissions[].scope` | string | 6% |  |
| `permissions[].viewAll` | bool | 94% |  |
| `updatedAt` | date | 100% | 2026-07-06 .. 2026-12-07 |

### personaccounts

0 documents.

_Empty collection._

### planitems

6 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `category` | string | 100% | scoring, valuation, analytics, crm, listing |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-06-23 |
| `creditCost` | int | 100% |  |
| `description` | string | 100% |  |
| `featureKey` | string | 100% |  |
| `key` | string | 100% |  |
| `name` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-06-23 .. 2026-06-23 |

### planoffers

0 documents.

_Empty collection._

### productreleases

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-17 .. 2026-09-05 |
| `entries` | array | 100% |  |
| `entries[]` | object | 100% |  |
| `entries[].body` | string | 100% |  |
| `entries[].ctaLabel` | string | 100% |  |
| `entries[].ctaPath` | string | 100% |  |
| `entries[].icon` | string | 100% |  |
| `entries[].key` | string | 100% |  |
| `entries[].navSectionKey` | string | 100% |  |
| `entries[].surfaces` | array | 100% |  |
| `entries[].surfaces[]` | string | 100% | panel, indicator, nav_badge, spotlight |
| `entries[].title` | string | 100% |  |
| `entries[].visibility` | object | 100% |  |
| `entries[].visibility.allPermissions` | array | 0% |  |
| `entries[].visibility.anyPermissions` | array | 0% |  |
| `entries[].visibility.anyPermissions[]` | string | 50% |  |
| `entries[].visibility.entitlementFeatures` | array | 0% |  |
| `entries[].visibility.sectionKeys` | array | 100% |  |
| `entries[].visibility.sectionKeys[]` | string | 100% |  |
| `expiresAt` | date | 100% | 2026-10-01 .. 2026-10-20 |
| `key` | string | 100% |  |
| `publishedAt` | date | 100% | 2026-08-17 .. 2026-09-05 |
| `spotlight` | object | 100% |  |
| `spotlight.body` | string | 100% |  |
| `spotlight.ctaLabel` | string | 100% |  |
| `spotlight.ctaPath` | string | 100% |  |
| `spotlight.enabled` | bool | 100% |  |
| `spotlight.headline` | string | 100% |  |
| `status` | string | 100% | published |
| `summary` | string | 100% |  |
| `title` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-08-17 .. 2026-09-05 |
| `version` | string | 100% |  |

### productreleasestates

26 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-08-16 .. 2026-12-08 |
| `interruptedReleaseKeys` | array | 50% |  |
| `interruptedReleaseKeys[]` | string | 50% |  |
| `lastInterruptAt` | date | 50% | 2026-08-18 .. 2026-10-03 |
| `lastOpenedAt` | date | 62% | 2026-08-18 .. 2026-10-05 |
| `neverShow` | bool | 100% |  |
| `organizationId` | objectId | 100% |  |
| `seenEntryKeys` | array | 62% |  |
| `seenEntryKeys[]` | string | 62% |  |
| `seenReleaseKeys` | array | 27% |  |
| `seenReleaseKeys[]` | string | 27% |  |
| `updatedAt` | date | 100% | 2026-08-19 .. 2026-12-08 |
| `userId` | objectId | 100% |  |

### promotions

0 documents.

_Empty collection._

### publicdirectorydirties

0 documents.

_Empty collection._

### publicgroups

0 documents.

_Empty collection._

### pushsubscriptions

0 documents.

_Empty collection._

### recordfiles

139 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-30 .. 2026-11-27 |
| `disputeHold` | bool | 95% |  |
| `documentType` | string | 96% | listing_agreement, booking_form, id_passport, payment_proof, signed_mou, form_i, test |
| `fileKey` | string | 100% |  |
| `form` | object | 38% |  |
| `form.expiresAt` | date | 4% | 2026-10-29 .. 2027-11-12 |
| `form.legacy` | bool | 11% |  |
| `form.number` | string | 4% |  |
| `form.parties` | array | 1% |  |
| `form.parties[]` | string | 1% |  |
| `form.signedAt` | date | 4% | 2026-10-27 .. 2026-11-19 |
| `form.type` | string | 38% | A, F |
| `legalHold` | bool | 95% |  |
| `mimeType` | string | 100% | application/pdf, image/png, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, video/mp4 |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `retainedUntil` | date | 33% | 2033-01-05 .. 2033-11-13 |
| `size` | int | 100% |  |
| `sourceObject` | string | 100% | SalesOrder, Lead, Opportunity |
| `sourceRecordId` | objectId | 100% |  |
| `uploadedBy` | objectId | 100% |  |

### recordshares

37 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accessLevel` | string | 100% | read, read_write |
| `createdAt` | date | 100% | 2026-09-16 .. 2026-12-08 |
| `granteeId` | objectId | 100% |  |
| `granteeType` | string | 100% | user |
| `organizationId` | objectId | 100% |  |
| `reason` | string | 100% |  |
| `recordId` | objectId | 100% |  |
| `resource` | string | 100% | deal |
| `rowCause` | string | 100% |  |
| `sharedBy` | objectId | 100% |  |
| `sourceTeamMemberId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-09-16 .. 2026-12-08 |

### refreshtokens

1885 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-11-09 .. 2026-12-08 |
| `expiresAt` | date | 100% | 2026-12-09 .. 2027-01-07 |
| `kind` | string | 100% | normal |
| `replacedByHash` | string | 82% |  |
| `revokedAt` | date | 94% | 2026-11-09 .. 2026-12-08 |
| `tokenHash` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-11-09 .. 2026-12-08 |
| `user` | objectId | 100% |  |

### rentals

0 documents.

_Empty collection._

### reportfolders

5 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-09-18 .. 2026-12-07 |
| `description` | string | 100% |  |
| `isSystem` | bool | 100% |  |
| `kind` | string | 100% | report, dashboard |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `shares` | array | 0% |  |
| `updatedAt` | date | 100% | 2026-09-18 .. 2026-12-07 |
| `visibility` | string | 100% |  |

### reports

67 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `chart` | object | 55% |  |
| `chart.categoryField` | string | 55% |  |
| `chart.options` | object | 2% |  |
| `chart.options.sort` | string | 2% |  |
| `chart.options.variant` | string | 2% |  |
| `chart.seriesField` | string | 4% |  |
| `chart.type` | string | 55% | column, bar, donut, line, pie, scatter |
| `chart.valueAgg` | string | 55% |  |
| `columns` | array | 18% |  |
| `columns[]` | object | 18% |  |
| `columns[].field` | string | 18% |  |
| `columns[].label` | string | 9% |  |
| `createdAt` | date | 100% | 2026-09-18 .. 2026-12-07 |
| `createdBy` | objectId | 100% |  |
| `description` | string | 97% |  |
| `filters` | object | 54% |  |
| `filters.children` | array | 25% |  |
| `filters.children[]` | object | 25% |  |
| `filters.children[].children` | array | 2% |  |
| `filters.children[].children[]` | object | 2% |  |
| `filters.children[].field` | string | 25% |  |
| `filters.children[].junctions` | array | 2% |  |
| `filters.children[].junctions[]` | string | 2% |  |
| `filters.children[].operator` | string | 25% |  |
| `filters.children[].value` | int/string/bool | 19% |  |
| `filters.field` | string | 28% |  |
| `filters.junctions` | array | 12% |  |
| `filters.junctions[]` | string | 12% |  |
| `filters.operator` | string | 28% |  |
| `filters.value` | bool/string/array | 25% |  |
| `filters.value[]` | string | 3% |  |
| `folderId` | objectId | 84% |  |
| `format` | string | 100% |  |
| `groupBy` | array | 72% |  |
| `groupBy[]` | object | 72% |  |
| `groupBy[].dateBucket` | string | 13% |  |
| `groupBy[].field` | string | 72% |  |
| `groupBy[].sortDir` | string | 72% |  |
| `joins` | array | 2% |  |
| `joins[]` | object | 2% |  |
| `joins[].alias` | string | 2% |  |
| `joins[].fieldApiName` | string | 2% |  |
| `joins[].kind` | string | 2% | parent |
| `joins[].targetObjectKey` | string | 2% |  |
| `name` | string | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownerId` | objectId | 100% |  |
| `rowLimit` | int | 100% |  |
| `schedule` | object | 2% |  |
| `schedule.dayOfWeek` | int | 2% |  |
| `schedule.enabled` | bool | 2% |  |
| `schedule.format` | string | 2% |  |
| `schedule.frequency` | string | 2% | weekly |
| `schedule.hour` | int | 2% |  |
| `schedule.recipients` | array | 2% |  |
| `schedule.recipients[]` | objectId | 2% |  |
| `shares` | array | 0% |  |
| `sort` | array | 15% |  |
| `sort[]` | object | 15% |  |
| `sort[].dir` | string | 15% |  |
| `sort[].field` | string | 15% |  |
| `summaries` | array | 58% |  |
| `summaries[]` | object | 58% |  |
| `summaries[].field` | string | 58% |  |
| `summaries[].fn` | string | 58% |  |
| `templateKey` | string | 2% |  |
| `timeBudgetMs` | int | 100% |  |
| `updatedAt` | date | 100% | 2026-09-18 .. 2026-12-07 |
| `visibility` | string | 100% |  |

### requirementdismissals

0 documents.

_Empty collection._

### roisnapshots

0 documents.

_Empty collection._

### salaryslips

0 documents.

_Empty collection._

### salescloudconfigs

6 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accountIndustries` | array | 100% |  |
| `accountIndustries[]` | object | 100% |  |
| `accountIndustries[].name` | string | 100% |  |
| `accountIndustries[].subIndustries` | array | 100% |  |
| `accountIndustries[].subIndustries[]` | string | 100% |  |
| `autoAddConverterToOpportunityTeam` | bool | 100% |  |
| `autoCreateTeamShares` | bool | 100% |  |
| `convertedLeadStatus` | string | 100% | Converted |
| `createdAt` | date | 100% | 2026-09-08 .. 2026-12-03 |
| `existingRecordUpdatePolicy` | string | 100% |  |
| `leadFieldMappings` | object | 17% |  |
| `leadFieldMappings.opportunity:name` | string | 17% |  |
| `leadSources` | array | 100% |  |
| `leadSources[]` | string | 100% |  |
| `objectLayouts` | array | 0% |  |
| `opportunityStages` | array | 100% |  |
| `opportunityStages[]` | object | 100% |  |
| `opportunityStages[]._id` | objectId | 100% |  |
| `opportunityStages[].active` | bool | 100% |  |
| `opportunityStages[].forecastCategory` | string | 100% | Commit, Pipeline, Best Case, Closed, Omitted |
| `opportunityStages[].isClosed` | bool | 100% |  |
| `opportunityStages[].isWon` | bool | 100% |  |
| `opportunityStages[].name` | string | 100% |  |
| `opportunityStages[].probability` | int | 100% |  |
| `opportunityStages[].requiredEvidence` | array | 0% |  |
| `opportunityStages[].requiredEvidence[]` | string | 100% |  |
| `opportunityStages[].requiredFields` | array | 0% |  |
| `opportunityStages[].requiredFields[]` | string | 100% |  |
| `opportunityStages[].sortOrder` | int | 100% |  |
| `opportunityStages[].templateKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `personAccountCustomerTypes` | array | 100% |  |
| `personAccountCustomerTypes[]` | string | 100% | individual, person, consumer |
| `personAccountsEnabled` | bool | 100% |  |
| `personAccountsEnabledAt` | date | 100% | 2026-09-17 .. 2026-12-03 |
| `probabilityEditable` | bool | 100% |  |
| `recordTypes` | array | 100% |  |
| `recordTypes[]` | object | 100% |  |
| `recordTypes[].active` | bool | 100% |  |
| `recordTypes[].allowedStageIds` | array | 100% |  |
| `recordTypes[].allowedStageIds[]` | objectId | 100% |  |
| `recordTypes[].availableProfileIds` | array | 0% |  |
| `recordTypes[].availableToAllProfiles` | bool | 100% |  |
| `recordTypes[].hiddenFields` | array | 0% |  |
| `recordTypes[].id` | string | 100% |  |
| `recordTypes[].isPersonType` | bool | 100% |  |
| `recordTypes[].name` | string | 100% |  |
| `recordTypes[].object` | string | 100% |  |
| `recordTypes[].requiredFields` | array | 100% |  |
| `recordTypes[].requiredFields[]` | string | 100% |  |
| `recordTypes[].salesOrderRecordTypeId` | string | 100% | primary, secondary, rental |
| `standardCustomFields` | array | 0% |  |
| `updatedAt` | date | 100% | 2026-10-25 .. 2026-12-03 |

### salesorderconfigs

38 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `commissionVat` | object | 5% |  |
| `commissionVat.ratePct` | int | 5% |  |
| `createdAt` | date | 100% | 2026-10-09 .. 2026-11-10 |
| `marketSettings` | array | 5% |  |
| `marketSettings[]` | object | 5% |  |
| `marketSettings[].approvalRequired` | bool | 5% |  |
| `marketSettings[].calculateWhen` | string | 3% |  |
| `marketSettings[].eligibilityStage` | string | 5% | Won |
| `marketSettings[].eligibilityStages` | array | 3% |  |
| `marketSettings[].eligibilityStages[]` | string | 3% | Won, Offer |
| `marketSettings[].eligibilityStatus` | string | 5% | approved |
| `marketSettings[].eligibilityWonStages` | bool | 3% |  |
| `marketSettings[].market` | string | 5% | primary, secondary, rental |
| `marketSettings[].requiredDocuments` | array | 5% |  |
| `marketSettings[].requiredDocuments[]` | object | 5% |  |
| `marketSettings[].requiredDocuments[].key` | string | 5% |  |
| `marketSettings[].requiredDocuments[].label` | string | 5% |  |
| `organizationId` | objectId | 100% |  |
| `ruleModelMigratedAt` | date | 100% | 2026-11-10 .. 2026-11-10 |
| `sourceRates` | array | 0% |  |
| `updatedAt` | date | 100% | 2026-11-10 .. 2026-11-27 |
| `updatedBy` | objectId | 5% |  |

### sendingdomains

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `claimToken` | string | 100% |  |
| `consecutiveFailures` | int | 100% |  |
| `createdAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `createdBy` | objectId | 100% |  |
| `dnsRecords` | array | 100% |  |
| `dnsRecords[]` | object | 100% |  |
| `dnsRecords[].host` | string | 100% |  |
| `dnsRecords[].purpose` | string | 100% | DKIM, Ownership (Brevo code), DMARC |
| `dnsRecords[].status` | bool | 100% |  |
| `dnsRecords[].type` | string | 100% | CNAME, TXT |
| `dnsRecords[].value` | string | 100% |  |
| `domain` | string | 100% | flipose.ae |
| `fromLocalPart` | string | 100% |  |
| `lastCheckedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |
| `organizationId` | objectId | 100% |  |
| `providerId` | string | 100% |  |
| `status` | string | 100% | pending |
| `updatedAt` | date | 100% | 2026-12-08 .. 2026-12-08 |

### seopages

2 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `changefreq` | string | 100% |  |
| `content` | string | 100% |  |
| `contentUpdatedAt` | date | 100% | 2026-09-11 .. 2026-09-11 |
| `createdAt` | date | 100% | 2026-09-11 .. 2026-09-11 |
| `createdBy` | objectId | 100% |  |
| `heroHeading` | string | 100% |  |
| `heroImage` | object | 100% |  |
| `heroImage.alt` | string | 100% |  |
| `heroImage.caption` | string | 50% |  |
| `heroImage.url` | string | 100% |  |
| `heroSubheading` | string | 100% |  |
| `includeInSitemap` | bool | 100% |  |
| `jsonLdType` | string | 100% | WebPage |
| `priority` | double | 100% |  |
| `publishedAt` | date | 100% | 2026-09-11 .. 2026-09-11 |
| `readingTimeMinutes` | int | 100% |  |
| `relatedLinks` | array | 100% |  |
| `relatedLinks[]` | object | 100% |  |
| `relatedLinks[].href` | string | 100% |  |
| `relatedLinks[].label` | string | 100% |  |
| `seo` | object | 100% |  |
| `seo.canonicalOverride` | string | 0% |  |
| `seo.faq` | array | 100% |  |
| `seo.faq[]` | object | 100% |  |
| `seo.faq[].answer` | string | 100% |  |
| `seo.faq[].question` | string | 100% |  |
| `seo.focusKeyword` | string | 100% |  |
| `seo.metaDescription` | string | 100% |  |
| `seo.metaTitle` | string | 100% |  |
| `seo.noindex` | bool | 100% |  |
| `seo.ogDescription` | string | 100% |  |
| `seo.ogImage` | object | 100% |  |
| `seo.ogImage.alt` | string | 100% |  |
| `seo.ogImage.caption` | string | 50% |  |
| `seo.ogImage.url` | string | 100% |  |
| `seo.ogTitle` | string | 100% |  |
| `seo.publishOverride` | object | 100% |  |
| `seo.publishOverride.codes` | array | 0% |  |
| `seo.secondaryKeywords` | array | 0% |  |
| `seo.validation` | object | 100% |  |
| `seo.validation.checkedAt` | date | 100% | 2026-09-11 .. 2026-09-11 |
| `seo.validation.errors` | array | 0% |  |
| `seo.validation.score` | int | 100% |  |
| `seo.validation.validatorVersion` | string | 100% |  |
| `seo.validation.warnings` | array | 100% |  |
| `seo.validation.warnings[]` | object | 100% |  |
| `slug` | string | 100% |  |
| `slugHistory` | array | 0% |  |
| `status` | string | 100% | published |
| `template` | string | 100% |  |
| `title` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-09-11 .. 2026-09-11 |
| `updatedBy` | objectId | 100% |  |
| `wordCount` | int | 100% |  |

### sequenceenrollments

0 documents.

_Empty collection._

### sequences

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `autoEnroll` | object | 100% |  |
| `autoEnroll.enabled` | bool | 100% |  |
| `autoEnroll.leadSources` | array | 0% |  |
| `createdAt` | date | 100% | 2026-11-21 .. 2026-11-21 |
| `createdBy` | objectId | 100% |  |
| `exitOn` | array | 100% |  |
| `exitOn[]` | string | 100% |  |
| `name` | string | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `status` | string | 100% | draft |
| `steps` | array | 100% |  |
| `steps[]` | object | 100% |  |
| `steps[].atHour` | null/int | 0% |  |
| `steps[].days` | int | 100% |  |
| `steps[].emailTemplateId` | objectId | 100% |  |
| `steps[].hours` | int | 100% |  |
| `steps[].key` | string | 100% |  |
| `steps[].kind` | string | 100% | whatsapp, wait, email, task |
| `steps[].task` | object | 100% |  |
| `steps[].task.dueInDays` | int | 100% |  |
| `steps[].task.subject` | string | 100% |  |
| `steps[].whatsapp` | object | 100% |  |
| `steps[].whatsapp.params` | array | 0% |  |
| `steps[].whatsapp.templateLanguage` | string | 100% |  |
| `steps[].whatsapp.templateName` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-11-21 .. 2026-11-21 |

### sharingrules

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `accessLevel` | string | 100% | read |
| `active` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-11-22 .. 2026-11-22 |
| `createdBy` | objectId | 100% |  |
| `label` | string | 100% |  |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `ownedByRoleId` | null | 0% |  |
| `resource` | string | 100% | commission_line |
| `sharedWithHierarchyNodeId` | null | 0% |  |
| `sharedWithPublicGroupId` | null | 0% |  |
| `sharedWithRoleId` | null | 0% |  |
| `sharedWithUserId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-11-22 .. 2026-11-22 |

### sharingsettings

197 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-07-06 .. 2026-12-03 |
| `defaultAccess` | string | 100% |  |
| `grantAccessToPeers` | bool | 99% |  |
| `grantAccessUsingHierarchies` | bool | 100% |  |
| `organizationId` | objectId | 100% |  |
| `resource` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-10-13 .. 2026-12-03 |

### slapolicies

0 documents.

_Empty collection._

### subscriptions

3 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `autoRenew` | bool | 100% |  |
| `createdAt` | date | 100% | 2026-06-23 .. 2026-08-24 |
| `createdBy` | objectId | 100% |  |
| `cycleStart` | date | 100% | 2026-06-23 .. 2026-12-03 |
| `grantedThisCycle` | int | 100% |  |
| `isTrial` | bool | 33% |  |
| `organizationId` | objectId | 100% |  |
| `packageKey` | string | 100% |  |
| `renewalDate` | date | 100% | 2026-07-23 .. 2027-01-03 |
| `status` | string | 100% | active, cancelled |
| `updatedAt` | date | 100% | 2026-07-15 .. 2026-12-08 |

### systemconfigs

15 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 67% |  |
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-03-16 .. 2026-10-18 |
| `description` | string | 100% |  |
| `key` | string | 100% |  |
| `updatedAt` | date | 100% | 2026-03-16 .. 2026-12-09 |
| `value` | string/bool/object | 100% |  |
| `value.acquiredAt` | date | 27% | 2026-11-02 .. 2026-12-09 |
| `value.buyFeedMode` | string | 7% | enabled |
| `value.capped` | bool | 7% |  |
| `value.excludeIncompletePublicListings` | bool | 7% |  |
| `value.expiresAt` | date | 27% | 2026-11-02 .. 2026-12-09 |
| `value.freshnessHalfLifeDays` | int | 7% |  |
| `value.lastStartedAt` | date | 7% | 2026-12-09 .. 2026-12-09 |
| `value.lastSucceededAt` | date | 7% | 2026-12-09 .. 2026-12-09 |
| `value.modified` | int | 7% |  |
| `value.offPlanFeedMode` | string | 7% | enabled |
| `value.owner` | string | 27% |  |
| `value.perAgent` | int | 7% |  |
| `value.perOrg` | int | 7% |  |
| `value.projectPageShareCap` | double | 7% |  |
| `value.rentFeedMode` | string | 7% | enabled |
| `value.rentalPageShareCap` | double | 7% |  |
| `value.scanned` | int | 7% |  |
| `value.status` | string | 7% | healthy |
| `value.unitPageShareCap` | double | 7% |  |
| `value.version` | int | 7% |  |
| `value.visibilityHighThreshold` | double | 7% |  |
| `value.visibilityMinimumObservations` | int | 7% |  |
| `value.visibilityModerateThreshold` | double | 7% |  |
| `value.visibilityWindowDays` | int | 7% |  |
| `value.zeroInventoryFlagDays` | int | 7% |  |

### templateblocks

0 documents.

_Empty collection._

### templatefolders

0 documents.

_Empty collection._

### upgraderequests

0 documents.

_Empty collection._

### usagerecords

0 documents.

_Empty collection._

### userpermissionsets

63 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 87% |  |
| `_id` | objectId | 100% |  |
| `assignedBy` | null/objectId | 84% |  |
| `createdAt` | date | 100% | 2026-07-06 .. 2026-12-03 |
| `permissionSet` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-07-06 .. 2026-12-03 |
| `user` | objectId | 100% |  |

### validationrules

460 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `active` | bool | 100% |  |
| `appliesOn` | array | 75% |  |
| `appliesOn[]` | string | 75% |  |
| `changeLog` | array | 100% |  |
| `changeLog[]` | object | 100% |  |
| `changeLog[].action` | string | 100% | create, deactivate, delete, activate |
| `changeLog[].at` | date | 100% | 2026-11-02 .. 2026-11-27 |
| `changeLog[].by` | object | 100% |  |
| `changeLog[].by.email` | string | 1% |  |
| `changeLog[].by.name` | string | 100% |  |
| `changeLog[].by.userId` | objectId | 100% |  |
| `changeLog[].fields` | array | 1% |  |
| `changeLog[].fields[]` | string | 1% |  |
| `changeLog[].version` | int | 100% |  |
| `codeEnforced` | bool | 41% |  |
| `condition` | object | 100% |  |
| `condition.children` | array | 33% |  |
| `condition.children[]` | object | 33% |  |
| `condition.children[].field` | string | 33% |  |
| `condition.children[].operator` | string | 33% |  |
| `condition.children[].value` | bool/string | 33% |  |
| `condition.field` | string | 67% |  |
| `condition.junctions` | array | 33% |  |
| `condition.junctions[]` | string | 33% |  |
| `condition.operator` | string | 67% |  |
| `condition.value` | string | 34% |  |
| `createdAt` | date | 100% | 2026-11-02 .. 2026-11-27 |
| `createdBy` | object | 100% |  |
| `createdBy.email` | string | 1% |  |
| `createdBy.name` | string | 100% |  |
| `createdBy.userId` | objectId | 100% |  |
| `deletedAt` | date | 0% | 2026-11-13 .. 2026-11-13 |
| `description` | string | 100% |  |
| `documentKey` | string | 58% |  |
| `documentLabel` | string | 58% |  |
| `emirates` | array | 33% |  |
| `emirates[]` | string | 33% |  |
| `errorField` | string | 8% |  |
| `errorMessage` | string | 100% |  |
| `legacyCode` | string | 75% |  |
| `locked` | bool | 41% |  |
| `name` | string | 100% |  |
| `objectKey` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `pack` | string | 41% |  |
| `recordTypes` | array | 66% |  |
| `recordTypes[]` | string | 66% | secondary, primary, rental |
| `regulator` | string | 41% |  |
| `runsAt` | string | 41% |  |
| `standardKey` | string | 99% |  |
| `updatedAt` | date | 100% | 2026-11-10 .. 2026-12-03 |
| `updatedBy` | object | 1% |  |
| `updatedBy.email` | string | 1% |  |
| `updatedBy.name` | string | 1% |  |
| `updatedBy.userId` | objectId | 1% |  |
| `version` | int | 100% |  |

### viewingsettings

0 documents.

_Empty collection._

### webhookdeliveries

0 documents.

_Empty collection._

### webhookendpoints

0 documents.

_Empty collection._

### webhookevents

4 documents.

| field | types | fill | values |
|---|---|---|---|
| `_id` | objectId | 100% |  |
| `createdAt` | date | 100% | 2026-12-03 .. 2026-12-03 |
| `data` | object | 25% |  |
| `data.unitId` | string | 25% |  |
| `occurredAt` | date | 100% | 2026-12-03 .. 2026-12-03 |
| `organizationId` | objectId | 100% |  |
| `type` | string | 100% | ping, listing.created |

### wellnessresources

0 documents.

_Empty collection._

### whatsappconfigs

0 documents.

_Empty collection._

### whatsappconversations

0 documents.

_Empty collection._

### whatsappmessages

0 documents.

_Empty collection._

### workflowruns

40 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `ancestry` | array | 0% |  |
| `attempts` | int | 100% |  |
| `authorUserId` | objectId | 100% |  |
| `cause` | object | 100% |  |
| `cause.actorUserId` | objectId | 100% |  |
| `cause.approval` | object | 2% |  |
| `cause.approval.decision` | string | 2% |  |
| `cause.approval.requestId` | objectId | 2% |  |
| `cause.approval.subjectType` | string | 2% |  |
| `cause.changedFields` | array | 57% |  |
| `cause.changedFields[]` | string | 57% |  |
| `cause.changes` | array | 57% |  |
| `cause.changes[]` | object | 57% |  |
| `cause.changes[].field` | string | 57% |  |
| `cause.changes[].from` | string/null | 57% |  |
| `cause.changes[].to` | string | 57% |  |
| `claimedAt` | date | 100% | 2026-11-12 .. 2026-12-08 |
| `conditions` | object | 100% |  |
| `conditions.matched` | bool | 100% |  |
| `conditions.results` | array | 95% |  |
| `conditions.results[]` | object | 95% |  |
| `conditions.results[].actual` | string/null/int | 85% |  |
| `conditions.results[].field` | string | 95% |  |
| `conditions.results[].label` | string | 95% |  |
| `conditions.results[].operator` | string | 95% |  |
| `conditions.results[].passed` | bool | 95% |  |
| `conditions.results[].value` | string | 85% |  |
| `createdAt` | date | 100% | 2026-11-12 .. 2026-12-08 |
| `definition` | object | 100% |  |
| `definition.actions` | array | 100% |  |
| `definition.actions[]` | object | 100% |  |
| `definition.actions[].config` | object | 100% |  |
| `definition.actions[].kind` | string | 100% | create_task, assign, notify, field_update |
| `definition.conditionTree` | null/object | 95% |  |
| `definition.conditionTree.children` | array | 30% |  |
| `definition.conditionTree.children[]` | object | 30% |  |
| `definition.conditionTree.field` | string | 65% |  |
| `definition.conditionTree.junctions` | array | 30% |  |
| `definition.conditionTree.junctions[]` | string | 30% |  |
| `definition.conditionTree.operator` | string | 65% |  |
| `definition.conditionTree.value` | string | 55% |  |
| `definition.name` | string | 100% |  |
| `definition.trigger` | object | 100% |  |
| `definition.trigger.changedTo` | string | 42% |  |
| `definition.trigger.fields` | array | 55% |  |
| `definition.trigger.fields[]` | string | 55% |  |
| `definition.trigger.kind` | string | 100% | field.changed, record.created, approval.decided |
| `definition.trigger.objectKey` | string | 100% |  |
| `definition.trigger.subjectType` | string | 2% |  |
| `finishedAt` | date | 100% | 2026-11-12 .. 2026-12-08 |
| `jobKey` | string | 100% |  |
| `needsAttention` | bool | 100% |  |
| `note` | string | 52% |  |
| `organizationId` | objectId | 100% |  |
| `outcome` | string | 100% |  |
| `runAfter` | date | 100% | 2026-11-12 .. 2026-12-08 |
| `startedAt` | date | 100% | 2026-11-12 .. 2026-12-08 |
| `status` | string | 100% | completed |
| `steps` | array | 48% |  |
| `steps[]` | object | 48% |  |
| `steps[].action` | string | 48% | create_task, notify, assign, field_update |
| `steps[].at` | date | 48% | 2026-11-12 .. 2026-12-08 |
| `steps[].attention` | bool | 2% |  |
| `steps[].detail` | string | 48% |  |
| `steps[].idempotencyKey` | string | 48% |  |
| `steps[].index` | int | 48% |  |
| `steps[].status` | string | 48% | completed, skipped |
| `trigger` | object | 100% |  |
| `trigger.kind` | string | 100% | field.changed, record.created, approval.decided |
| `trigger.objectKey` | string | 100% |  |
| `trigger.recordId` | objectId | 100% |  |
| `updatedAt` | date | 100% | 2026-11-12 .. 2026-12-08 |
| `workflowId` | objectId | 100% |  |

### workflows

7 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `actions` | array | 100% |  |
| `actions[]` | object | 100% |  |
| `actions[].config` | object | 100% |  |
| `actions[].config.body` | string | 14% |  |
| `actions[].config.description` | string | 71% |  |
| `actions[].config.dueIn` | object | 14% |  |
| `actions[].config.dueInDays` | int | 86% |  |
| `actions[].config.field` | string | 14% |  |
| `actions[].config.ownerField` | string | 29% |  |
| `actions[].config.reassign` | bool | 29% |  |
| `actions[].config.recipientMode` | string | 86% | author, record_owner |
| `actions[].config.reminderMinutes` | int | 14% |  |
| `actions[].config.subject` | string | 86% |  |
| `actions[].config.title` | string | 29% |  |
| `actions[].config.value` | string | 14% |  |
| `actions[].kind` | string | 100% | create_task, notify, assign, field_update |
| `active` | bool | 100% |  |
| `authoredBy` | object | 100% |  |
| `authoredBy.email` | string | 100% |  |
| `authoredBy.name` | string | 100% |  |
| `authoredBy.userId` | objectId | 100% |  |
| `conditionTree` | object | 86% |  |
| `conditionTree.children` | array | 29% |  |
| `conditionTree.children[]` | object | 29% |  |
| `conditionTree.children[].field` | string | 29% |  |
| `conditionTree.children[].operator` | string | 29% |  |
| `conditionTree.children[].value` | string | 29% |  |
| `conditionTree.field` | string | 57% |  |
| `conditionTree.junctions` | array | 29% |  |
| `conditionTree.junctions[]` | string | 29% |  |
| `conditionTree.operator` | string | 57% |  |
| `conditionTree.value` | string | 43% |  |
| `createdAt` | date | 100% | 2026-11-15 .. 2026-11-17 |
| `description` | string | 71% |  |
| `lastRunAt` | date | 100% | 2026-11-15 .. 2026-12-08 |
| `name` | string | 100% |  |
| `organizationId` | objectId | 100% |  |
| `trigger` | object | 100% |  |
| `trigger.changedTo` | string | 57% |  |
| `trigger.fields` | array | 57% |  |
| `trigger.fields[]` | string | 57% |  |
| `trigger.kind` | string | 100% | field.changed, record.created, approval.decided |
| `trigger.objectKey` | string | 100% |  |
| `trigger.subjectType` | string | 14% |  |
| `updatedAt` | date | 100% | 2026-11-15 .. 2026-12-08 |

### workflowschedules

0 documents.

_Empty collection._

### workspacehandoffs

0 documents.

_Empty collection._

### workspacehosts

1 documents.

| field | types | fill | values |
|---|---|---|---|
| `__v` | int | 100% |  |
| `_id` | objectId | 100% |  |
| `attempts` | int | 100% |  |
| `createdAt` | date | 100% | 2026-12-07 .. 2026-12-07 |
| `createdBy` | objectId | 100% |  |
| `dnsRecordId` | string | 100% |  |
| `label` | string | 100% |  |
| `lastAttemptAt` | date | 100% | 2026-12-07 .. 2026-12-07 |
| `organizationId` | objectId | 100% |  |
| `primary` | bool | 100% |  |
| `status` | string | 100% | active |
| `updatedAt` | date | 100% | 2026-12-07 .. 2026-12-07 |
