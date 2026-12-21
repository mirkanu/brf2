# Route shapes

The settled route shapes, one row per collection entry. The redirect map
(cutover, issue #49) is generated from this record: every row is an old URL
and the URL it now lives at.

Regenerate with `node scripts/gen-route-shapes.ts`.

The rules, in one place:

| Content | Route |
| --- | --- |
| Journal article with an issue | `/journal/issue/issue-NN/<slug>/` |
| Literature entry | `/literature/<slug>/` |
| Conference with a year | `/conferences/<year>/` |
| Conference with no year | `/conferences/<slug>/` |
| Podcast | `/podcasts/<slug>/` |
| Page | the path its `legacyPath` names, or the route it was folded into |

The helper that owns these rules is `src/lib/routes.ts`. A route is never
written by hand at a call site.

## Journal articles

| Entry | Old URL | Route |
| --- | --- | --- |
| Correspondence: Forgotten Spurgeon &amp; Common Grace | `/journal/articles/7lslnnor5qaha6m607pcocrgtlfgl7` | `/journal/issue/issue-13/7lslnnor5qaha6m607pcocrgtlfgl7/` |
| Editorial - On Being Reformed | `/journal/articles/articles/articles/category/editorial-on-being-reformed` | `/journal/issue/issue-36/articles-articles-category-editorial-on-being-reformed/` |
| A Friendly Dialogue of Infant Baptism | `/journal/articles/articles/category/a-friendly-dialogue-of-infant-baptism` | `/journal/issue/issue-34/articles-category-a-friendly-dialogue-of-infant-baptism/` |
| A History of Biblical Fasting (1) | `/journal/articles/articles/category/a-history-of-biblical-fasting-1` | `/journal/issue/issue-57/articles-category-a-history-of-biblical-fasting-1/` |
| A Report on the 2012 BRF Family Conference | `/journal/articles/articles/category/a-report-on-the-2012-brf-family-conference` | `/journal/issue/issue-57/articles-category-a-report-on-the-2012-brf-family-conference/` |
| Anatomy of a Revival (2) | `/journal/articles/articles/category/anatomy-of-a-revival-2` | `/journal/issue/issue-41/articles-category-anatomy-of-a-revival-2/` |
| Anatomy of a Revival (4) | `/journal/articles/articles/category/anatomy-of-a-revival-4` | `/journal/issue/issue-43/articles-category-anatomy-of-a-revival-4/` |
| Anatomy of a Revival (5) | `/journal/articles/articles/category/anatomy-of-a-revival-5` | `/journal/issue/issue-44/articles-category-anatomy-of-a-revival-5/` |
| Anatomy of Revival (1) | `/journal/articles/articles/category/anatomy-of-revival-1` | `/journal/issue/issue-40/articles-category-anatomy-of-revival-1/` |
| Book Review: "2000 Years of Christ's Power" by N. R. Needham | `/journal/articles/articles/category/book-review-2000-years-of-christs-power` | `/journal/issue/issue-36/articles-category-book-review-2000-years-of-christs-power/` |
| Book Review: "The Rock Whence We Are Hewn" by Henry Danhof and Herman Hoeksema | `/journal/articles/articles/category/book-review-4` | `/journal/issue/issue-65/articles-category-book-review-4/` |
| Book Review Article: John Wesley, False Prophet of Free Will | `/journal/articles/articles/category/book-review-article-john-wesley-false-prophet-of-free-will` | `/journal/issue/issue-40/articles-category-book-review-article-john-wesley-false-prophet-of-free-will/` |
| Book Review: Grace and Assurance | `/journal/articles/articles/category/book-review-grace-and-assurance` | `/journal/issue/issue-69/articles-category-book-review-grace-and-assurance/` |
| Book Review: "Return to Rome" by Francis Beckwith | `/journal/articles/articles/category/book-review-return-to-rome` | `/journal/issue/issue-58/articles-category-book-review-return-to-rome/` |
| Book Review: "Trinity and Covenant" by David Engelsma | `/journal/articles/articles/category/book-review-trinity-and-covenant` | `/journal/issue/issue-48/articles-category-book-review-trinity-and-covenant/` |
| Book Review: "Wesley and Men Who Followed" by Iain Murray | `/journal/articles/articles/category/book-review-wesley-and-men-who-followed` | `/journal/issue/issue-38/articles-category-book-review-wesley-and-men-who-followed/` |
| BRF Conference 2016 Report | `/journal/articles/articles/category/brf-conference-2016-report` | `/journal/issue/issue-65/articles-category-brf-conference-2016-report/` |
| Christian Humility | `/journal/articles/articles/category/christian-humility` | `/journal/issue/issue-71/articles-category-christian-humility/` |
| Book Review: "Come Out From Among Them" by John Calvin | `/journal/articles/articles/category/come-out-from-among-them` | `/journal/issue/issue-43/articles-category-come-out-from-among-them/` |
| Common Grace in Abraham Kuyper’s Lectures on Calvinism | `/journal/articles/articles/category/common-grace-in-abraham-kuypers-lectures-on-calvinism` | `/journal/issue/issue-71/articles-category-common-grace-in-abraham-kuypers-lectures-on-calvinism/` |
| Cunningham on Infant Baptism (2) | `/journal/articles/articles/category/cunningham-on-infant-baptism-2` | `/journal/issue/issue-44/articles-category-cunningham-on-infant-baptism-2/` |
| Doctrinal Doublespeak | `/journal/articles/articles/category/doctrinal-doublespeak` | `/journal/issue/issue-73/articles-category-doctrinal-doublespeak/` |
| Dordt's Defence of the Gospel: Rejection of Errors | `/journal/articles/articles/category/dordts-defence-of-the-gospel-rejection-of-errors` | `/journal/issue/issue-69/articles-category-dordts-defence-of-the-gospel-rejection-of-errors/` |
| Editorial Book Review: "The Undercover Revolution" by Iain Murray | `/journal/articles/articles/category/editorial-2` | `/journal/issue/issue-52/articles-category-editorial-2/` |
| Editorial: A Critique of Sam Waldon's The Crux of the Free Offer of the Gospel | `/journal/articles/articles/category/editorial-a-critique-of-sam-waldons-the-crux-of-the-free-offer-of-the-gospel-rev-martin-mcgeown` | `/journal/issue/issue-70/articles-category-editorial-a-critique-of-sam-waldons-the-crux-of-the-free-offer-of-the-gospel-rev-martin-mcgeown/` |
| Editorial: A Double-Minded God Unstable in All His Ways (2) | `/journal/articles/articles/category/editorial-a-double-minded-god-unstable-in-all-his-ways-1` | `/journal/issue/issue-58/articles-category-editorial-a-double-minded-god-unstable-in-all-his-ways-1/` |
| Editorial: Answering the Fool | `/journal/articles/articles/category/editorial-answering-the-fool` | `/journal/issue/issue-68/articles-category-editorial-answering-the-fool/` |
| Editorial: Beholding Jehovah’s Desolations | `/journal/articles/articles/category/editorial-beholding-jehovahs-desolations` | `/journal/issue/issue-71/articles-category-editorial-beholding-jehovahs-desolations/` |
| Editorial: Hating Our Family: Necessary For Christian Discipleship | `/journal/articles/articles/category/editorial-hating-our-family-necessary-for-christian-discipleship` | `/journal/issue/issue-72/articles-category-editorial-hating-our-family-necessary-for-christian-discipleship/` |
| Editorial: Hypercalvinist! (7) | `/journal/articles/articles/category/editorial-hypercalvinist-7` | `/journal/issue/issue-65/articles-category-editorial-hypercalvinist-7/` |
| Editorial - Justification By Faith Alone | `/journal/articles/articles/category/editorial-justification-by-faith-alone` | `/journal/issue/issue-39/articles-category-editorial-justification-by-faith-alone/` |
| Editorial - Marriage &amp; Divorce | `/journal/articles/articles/category/editorial-marriage-divorce` | `/journal/issue/issue-44/articles-category-editorial-marriage-divorce/` |
| Editorial - More on Baptism (1) | `/journal/articles/articles/category/editorial-more-on-baptism-1` | `/journal/issue/issue-40/articles-category-editorial-more-on-baptism-1/` |
| Editorial - More on Baptism (2) | `/journal/articles/articles/category/editorial-more-on-baptism-2` | `/journal/issue/issue-41/articles-category-editorial-more-on-baptism-2/` |
| Editorial - More on Baptism (4) | `/journal/articles/articles/category/editorial-more-on-baptism-4` | `/journal/issue/issue-43/articles-category-editorial-more-on-baptism-4/` |
| Editorial: "Packing It All In" | `/journal/articles/articles/category/editorial-packing-it-all-in` | `/journal/issue/issue-49/articles-category-editorial-packing-it-all-in/` |
| Editorial: Paul Washer’s Miserable Doctrine of Assurance | `/journal/articles/articles/category/editorial-paul-washers-miserable-doctrine-of-assurance` | `/journal/issue/issue-66/articles-category-editorial-paul-washers-miserable-doctrine-of-assurance/` |
| Editorial: The Love of the Truth | `/journal/articles/articles/category/editorial-the-love-of-the-truth` | `/journal/issue/issue-50/articles-category-editorial-the-love-of-the-truth/` |
| Editorial: The (Ongoing) Necessity of Reforming the Church | `/journal/articles/articles/category/editorial-the-ongoing-necessity-of-reforming-the-church` | `/journal/issue/issue-67/articles-category-editorial-the-ongoing-necessity-of-reforming-the-church/` |
| Editorial: The Pastoral Value of the Canons of Dordt | `/journal/articles/articles/category/editorial-the-pastoral-value-of-the-canons-of-dordt` | `/journal/issue/issue-69/articles-category-editorial-the-pastoral-value-of-the-canons-of-dordt/` |
| Editorial - Why Churches Fail | `/journal/articles/articles/category/editorial-why-churches-fail` | `/journal/issue/issue-38/articles-category-editorial-why-churches-fail/` |
| Evaluating "Tamate" Past and Present: James Chalmers (1841-1901) | `/journal/articles/articles/category/evaluating-tamate-past-and-present-james-chalmers-1841-1901` | `/journal/issue/issue-34/articles-category-evaluating-tamate-past-and-present-james-chalmers-1841-1901/` |
| Family Conference - 2002 | `/journal/articles/articles/category/family-conference-2002` | `/journal/issue/issue-36/articles-category-family-conference-2002/` |
| God's Universal Church: A Report on the 2018 BRF Conference | `/journal/articles/articles/category/gods-universal-church-a-report-on-the-2018-brf-conference` | `/journal/issue/issue-68/articles-category-gods-universal-church-a-report-on-the-2018-brf-conference/` |
| Horatio Spafford: Not Well With His Soul | `/journal/articles/articles/category/horatio-spafford-not-well-with-his-soul` | `/journal/issue/issue-65/articles-category-horatio-spafford-not-well-with-his-soul/` |
| House-Churchism: An Ecclesiastical Panacea or Poison? (2) | `/journal/articles/articles/category/house-churchism-an-ecclesiastical-panacea-or-poison-2` | `/journal/issue/issue-70/articles-category-house-churchism-an-ecclesiastical-panacea-or-poison-2/` |
| Infant Baptism | `/journal/articles/articles/category/infant-baptism` | `/journal/issue/issue-43/articles-category-infant-baptism/` |
| James and Paul on Justification | `/journal/articles/articles/category/james-and-paul-on-justification` | `/journal/issue/issue-58/articles-category-james-and-paul-on-justification/` |
| John Calvin on the Last Days in II Timothy 3 | `/journal/articles/articles/category/john-calvin-on-the-last-days-in-ii-timothy-3` | `/journal/issue/issue-72/articles-category-john-calvin-on-the-last-days-in-ii-timothy-3/` |
| John Calvin on the Wonder of the Psalms | `/journal/articles/articles/category/john-calvin-on-the-wonder-of-the-psalms` | `/journal/issue/issue-66/articles-category-john-calvin-on-the-wonder-of-the-psalms/` |
| John Knox's Life &amp; Early Writings | `/journal/articles/articles/category/john-knoxs-life-early-writings` | `/journal/issue/issue-43/articles-category-john-knoxs-life-early-writings/` |
| Keeping God's Covenant - Impressions of the BRF Conference | `/journal/articles/articles/category/keeping-gods-covenant` | `/journal/issue/issue-41/articles-category-keeping-gods-covenant/` |
| Letter to the Editor: On education in the church and singleness | `/journal/articles/articles/category/letter-to-the-editor-1` | `/journal/issue/issue-39/articles-category-letter-to-the-editor-1/` |
| Letter to the Editor | `/journal/articles/articles/category/letter-to-the-editor-2` | `/journal/issue/issue-50/articles-category-letter-to-the-editor-2/` |
| Letter to the Editor regarding divorce | `/journal/articles/articles/category/letters-1` | `/journal/issue/issue-46/articles-category-letters-1/` |
| Letters (Baptism) | `/journal/articles/articles/category/letters` | `/journal/issue/issue-41/articles-category-letters/` |
| Luther Concerning Rebaptism | `/journal/articles/articles/category/luther-concerning-rebaptism` | `/journal/issue/issue-67/articles-category-luther-concerning-rebaptism/` |
| Martin Luther and God's Saving Righteousness (3) | `/journal/articles/articles/category/martin-luther-and-gods-saving-righteousness-3` | `/journal/issue/issue-70/articles-category-martin-luther-and-gods-saving-righteousness-3/` |
| New Editor! | `/journal/articles/articles/category/new-editor` | `/journal/issue/issue-73/articles-category-new-editor/` |
| Of Catechising &amp; Covenant Faithfulness | `/journal/articles/articles/category/of-catechising-covenant-faithfulness` | `/journal/issue/issue-39/articles-category-of-catechising-covenant-faithfulness/` |
| Of Infant Baptism | `/journal/articles/articles/category/of-infant-baptism` | `/journal/issue/issue-41/articles-category-of-infant-baptism/` |
| Our Covenant God: Friend, Husband and Father (1) | `/journal/articles/articles/category/our-covenant-god-friend-husband-and-father-1` | `/journal/issue/issue-65/articles-category-our-covenant-god-friend-husband-and-father-1/` |
| Our Covenant God: Friend, Husband and Father (2) | `/journal/articles/articles/category/our-covenant-god-friend-husband-and-father-2` | `/journal/issue/issue-66/articles-category-our-covenant-god-friend-husband-and-father-2/` |
| Our Covenant God: Friend, Husband and Father (3) | `/journal/articles/articles/category/our-covenant-god-friend-husband-and-father-3` | `/journal/issue/issue-68/articles-category-our-covenant-god-friend-husband-and-father-3/` |
| Our Covenant God: Friend, Husband and Father (4) | `/journal/articles/articles/category/our-covenant-god-friend-husband-and-father-4` | `/journal/issue/issue-69/articles-category-our-covenant-god-friend-husband-and-father-4/` |
| Pandemic Weariness | `/journal/articles/articles/category/pandemic-weariness` | `/journal/issue/issue-71/articles-category-pandemic-weariness/` |
| Personal Reflection on the 2008 BRF Conference | `/journal/articles/articles/category/personal-reflection-on-the-2008-brf-conference` | `/journal/issue/issue-50/articles-category-personal-reflection-on-the-2008-brf-conference/` |
| Separate Powers and Complementary Ministries | `/journal/articles/articles/category/separate-powers-and-complementary-ministries` | `/journal/issue/issue-34/articles-category-separate-powers-and-complementary-ministries/` |
| Spiritual Gifts | `/journal/articles/articles/category/spiritual-gifts` | `/journal/issue/issue-66/articles-category-spiritual-gifts/` |
| The Belgic: A “Confession of The Gospel in All Its Riches” | `/journal/articles/articles/category/the-belgic-a-confession-of-the-gospel-in-all-its-riches` | `/journal/issue/issue-71/articles-category-the-belgic-a-confession-of-the-gospel-in-all-its-riches/` |
| The Controversy over Exclusive Psalmody | `/journal/articles/articles/category/the-controversy-over-exclusive-psalmody` | `/journal/issue/issue-39/articles-category-the-controversy-over-exclusive-psalmody/` |
| The Editorial: "Except it be for Fornication" | `/journal/articles/articles/category/the-editorial-except-it-be-for-fornication` | `/journal/issue/issue-48/articles-category-the-editorial-except-it-be-for-fornication/` |
| The Image of God in Man: A Reformed Reassessment (1) | `/journal/articles/articles/category/the-image-of-god-in-man-a-reformed-reassessment-1` | `/journal/issue/issue-36/articles-category-the-image-of-god-in-man-a-reformed-reassessment-1/` |
| The Image of God in Man: A Reformed Reassessment (2) | `/journal/articles/articles/category/the-image-of-god-in-man-a-reformed-reassessment-2` | `/journal/issue/issue-37/articles-category-the-image-of-god-in-man-a-reformed-reassessment-2/` |
| The Image of God in Man: A Reformed Reassessment (3) | `/journal/articles/articles/category/the-image-of-god-in-man-a-reformed-reassessment-3` | `/journal/issue/issue-38/articles-category-the-image-of-god-in-man-a-reformed-reassessment-3/` |
| The "Offer" of Grace in the Westminster Standards | `/journal/articles/articles/category/the-offer-of-grace-in-the-westminster-standards` | `/journal/issue/issue-72/articles-category-the-offer-of-grace-in-the-westminster-standards/` |
| The Resurrection of a French Heresy: Joshua De La Place's Denial of the Immediate Imputation of Adam's Sin to His Posterity (2) | `/journal/articles/articles/category/the-resurrection-of-a-french-heresy-joshua-de-la-places-denial-of-the-immediate-imputation-of-adams-sin-to-his-posterity-2` | `/journal/issue/issue-58/articles-category-the-resurrection-of-a-french-heresy-joshua-de-la-places-denial-of-the-immediate-imputation-of-adams-sin-to-his-posterity-2/` |
| Two Men From Trier: Karl Marx (and Communism) and Caspar Olevianus (and the Heidelberg Catechism) | `/journal/articles/articles/category/two-men-from-trier-karl-marx-and-communism-and-caspar-olevianus-and-the-heidelberg-catechism` | `/journal/issue/issue-73/articles-category-two-men-from-trier-karl-marx-and-communism-and-caspar-olevianus-and-the-heidelberg-catechism/` |
| Unfolding Covenant History, Volume 6: A Review | `/journal/articles/articles/category/unfolding-covenant-history-volume-6-a-review` | `/journal/issue/issue-71/articles-category-unfolding-covenant-history-volume-6-a-review/` |
| What about Israel (2) | `/journal/articles/articles/category/what-about-israel-2` | `/journal/issue/issue-58/articles-category-what-about-israel-2/` |
| A book review of Jonathan Moore's book on English Hypothetical Universalism | `/journal/articles/british-reformed-journal/c62-issue-49-summer-2008/a-book-review-of-jonathan-moores-book-on-english-hypothetical-universalism` | `/journal/issue/issue-49/british-reformed-journal-c62-issue-49-summer-2008-a-book-review-of-jonathan-moores-book-on-english-hypothetical-universalism/` |
| Book Review: "Trinity and Covenant: God as Holy Family" by David Engelsma | `/journal/articles/british-reformed-journal/c62-issue-49-summer-2008/book-review-trinity-and-covenant-god-as-holy-family-by-david-engelsma` | `/journal/issue/issue-49/british-reformed-journal-c62-issue-49-summer-2008-book-review-trinity-and-covenant-god-as-holy-family-by-david-engelsma/` |
| Fundamentalists and the "Incorruptible" Blood of Christ(3) | `/journal/articles/british-reformed-journal/c62-issue-49-summer-2008/fundamentalists-and-the-incorruptible-blood-3` | `/journal/issue/issue-49/british-reformed-journal-c62-issue-49-summer-2008-fundamentalists-and-the-incorruptible-blood-3/` |
| The 1,000 Years of Revelation 20 (2) | `/journal/articles/british-reformed-journal/c62-issue-49-summer-2008/the-1000-years-of-revelation-20-2` | `/journal/issue/issue-49/british-reformed-journal-c62-issue-49-summer-2008-the-1000-years-of-revelation-20-2/` |
| The Free Offer Issue (5) | `/journal/articles/british-reformed-journal/c62-issue-49-summer-2008/the-free-offer-issue-5` | `/journal/issue/issue-49/british-reformed-journal-c62-issue-49-summer-2008-the-free-offer-issue-5/` |
| The "Free Offer" Controversy | `/journal/articles/british-reformed-journal/issue-07-july-september-1994/the-qfree-offerq-controversy` | `/journal/issue/issue-07/british-reformed-journal-issue-07-july-september-1994-the-qfree-offerq-controversy/` |
| The Fight for the Reformed Faith: DEBATE ON REDEMPTION AT THE WESTMINSTER ASSEMBLY | `/journal/articles/british-reformed-journal/issue-09-january-march-1995/the-fight-for-the-reformed-faith` | `/journal/issue/issue-13/british-reformed-journal-issue-09-january-march-1995-the-fight-for-the-reformed-faith/` |
| Calvinism and Preaching (1): Total Depravity | `/journal/articles/british-reformed-journal/issue-1-january-march-1993/calvinism-and-preaching-1-total-depravity` | `/journal/issue/issue-01/british-reformed-journal-issue-1-january-march-1993-calvinism-and-preaching-1-total-depravity/` |
| Who Was John Calvin? | `/journal/articles/british-reformed-journal/issue-1-january-march-1993/who-was-john-calvin` | `/journal/issue/issue-01/british-reformed-journal-issue-1-january-march-1993-who-was-john-calvin/` |
| Editorial: Personal Reflections on the Reformed Faith | `/journal/articles/british-reformed-journal/issue-1-january-march-1993/why-another-reformed-journal-2` | `/journal/issue/issue-01/british-reformed-journal-issue-1-january-march-1993-why-another-reformed-journal-2/` |
| Why Another Reformed Journal? | `/journal/articles/british-reformed-journal/issue-1-january-march-1993/why-another-reformed-journal` | `/journal/issue/issue-01/british-reformed-journal-issue-1-january-march-1993-why-another-reformed-journal/` |
| Free Will? | `/journal/articles/british-reformed-journal/issue-11-july-september-1995/free-will` | `/journal/issue/issue-11/british-reformed-journal-issue-11-july-september-1995-free-will/` |
| The Well-Meant Offer and Reprobation | `/journal/articles/british-reformed-journal/issue-12-october-december-1995/the-well-meant-offer-and-reprobation` | `/journal/issue/issue-12/british-reformed-journal-issue-12-october-december-1995-the-well-meant-offer-and-reprobation/` |
| Logic and Scripture | `/journal/articles/british-reformed-journal/issue-13-january-march-1996/logic-and-scripture` | `/journal/issue/issue-13/british-reformed-journal-issue-13-january-march-1996-logic-and-scripture/` |
| The Covenant with Creation | `/journal/articles/british-reformed-journal/issue-14-april-june-1996/the-covenant-with-creation` | `/journal/issue/issue-14/british-reformed-journal-issue-14-april-june-1996-the-covenant-with-creation/` |
| Edited Half Away: Further Considerations of Banner of Truth Edition of Pink’s Sovereignty of God | `/journal/articles/british-reformed-journal/issue-17-january-march-1997/edited-half-away-further-considerations-of-banner-of-truth-edition-of-pinks-sovereignty-of-god` | `/journal/issue/issue-17/british-reformed-journal-issue-17-january-march-1997-edited-half-away-further-considerations-of-banner-of-truth-edition-of-pinks-sovereignty-of-god/` |
| Correspondence: Hebrew Vowel Points | `/journal/articles/british-reformed-journal/issue-19-july-september-1997/correspondence` | `/journal/issue/issue-19/british-reformed-journal-issue-19-july-september-1997-correspondence/` |
| Recommended Reading on Revivals | `/journal/articles/british-reformed-journal/issue-19-july-september-1997/recommended-reading-on-revivals` | `/journal/issue/issue-19/british-reformed-journal-issue-19-july-september-1997-recommended-reading-on-revivals/` |
| Say: Shibboleth! Say... Revival! | `/journal/articles/british-reformed-journal/issue-19-july-september-1997/say-shibboleth-say-revival` | `/journal/issue/issue-19/british-reformed-journal-issue-19-july-september-1997-say-shibboleth-say-revival/` |
| The Great Revival of Religion 1740-1745 (1) | `/journal/articles/british-reformed-journal/issue-19-july-september-1997/the-great-revival-of-religion-1740-1745-1` | `/journal/issue/issue-19/british-reformed-journal-issue-19-july-september-1997-the-great-revival-of-religion-1740-1745-1/` |
| The Last of the Calvinistic Methodists: D. M. Lloyd-Jones and His Problematic "Revival" Theology | `/journal/articles/british-reformed-journal/issue-19-july-september-1997/the-last-of-the-calvinistic-methodists-d-m-lloyd-jones-and-his-problematic-qrevivalq-theology` | `/journal/issue/issue-19/british-reformed-journal-issue-19-july-september-1997-the-last-of-the-calvinistic-methodists-d-m-lloyd-jones-and-his-problematic-qrevivalq-theology/` |
| The "Great Awakening" - Was it? | `/journal/articles/british-reformed-journal/issue-19-july-september-1997/the-qgreat-awakeningq-was-it` | `/journal/issue/issue-19/british-reformed-journal-issue-19-july-september-1997-the-qgreat-awakeningq-was-it/` |
| Calvinism and Preaching (2): Unconditional Election | `/journal/articles/british-reformed-journal/issue-2-april-june-1993/calvinism-and-preaching-2-unconditional-election` | `/journal/issue/issue-02/british-reformed-journal-issue-2-april-june-1993-calvinism-and-preaching-2-unconditional-election/` |
| Sin and Its Consequences | `/journal/articles/british-reformed-journal/issue-2-april-june-1993/sin-and-its-consequences` | `/journal/issue/issue-02/british-reformed-journal-issue-2-april-june-1993-sin-and-its-consequences/` |
| The Development of the Covenant of Grace (1): The Idea of the Covenant (1) | `/journal/articles/british-reformed-journal/issue-2-april-june-1993/the-development-of-the-covenant-of-grace-1-the-idea-of-the-covenant-1` | `/journal/issue/issue-02/british-reformed-journal-issue-2-april-june-1993-the-development-of-the-covenant-of-grace-1-the-idea-of-the-covenant-1/` |
| The Work of the Measbro Dyke Congregation in Barnsley | `/journal/articles/british-reformed-journal/issue-2-april-june-1993/the-work-of-the-measbro-dyke-congregation-in-barnsley` | `/journal/issue/issue-02/british-reformed-journal-issue-2-april-june-1993-the-work-of-the-measbro-dyke-congregation-in-barnsley/` |
| Westminster Confession of Faith Ch. 2: God and the Holy Trinity | `/journal/articles/british-reformed-journal/issue-2-april-june-1993/westminster-confession-of-faith-ch-2-god-and-the-holy-trinity` | `/journal/issue/issue-02/british-reformed-journal-issue-2-april-june-1993-westminster-confession-of-faith-ch-2-god-and-the-holy-trinity/` |
| Who Was John Knox? | `/journal/articles/british-reformed-journal/issue-2-april-june-1993/who-was-john-knox` | `/journal/issue/issue-02/british-reformed-journal-issue-2-april-june-1993-who-was-john-knox/` |
| The Great Revival of Religion 1740-1745 (2) | `/journal/articles/british-reformed-journal/issue-20-october-december-1997/the-great-revival-of-religion-1740-1745-2` | `/journal/issue/issue-20/british-reformed-journal-issue-20-october-december-1997-the-great-revival-of-religion-1740-1745-2/` |
| A Plea for Creeds | `/journal/articles/british-reformed-journal/issue-21-january-march-1998/a-plea-for-creeds` | `/journal/issue/issue-21/british-reformed-journal-issue-21-january-march-1998-a-plea-for-creeds/` |
| Adoption: A Theological Exposition of a Neglected Doctrine | `/journal/articles/british-reformed-journal/issue-25-january-march-1999/adoption-a-theological-exposition-of-a-neglected-doctrine` | `/journal/issue/issue-25/british-reformed-journal-issue-25-january-march-1999-adoption-a-theological-exposition-of-a-neglected-doctrine/` |
| The Controversy over Exclusive Psalmody | `/journal/articles/british-reformed-journal/issue-27-july-september-1999/the-controversy-over-exclusive-psalmody` | `/journal/issue/issue-27/british-reformed-journal-issue-27-july-september-1999-the-controversy-over-exclusive-psalmody/` |
| The Meaning of Baptism with Special Reference to the Baptist View (1) | `/journal/articles/british-reformed-journal/issue-29-january-march-2000/the-meaning-of-baptism-with-special-reference-to-the-baptist-view-1` | `/journal/issue/issue-29/british-reformed-journal-issue-29-january-march-2000-the-meaning-of-baptism-with-special-reference-to-the-baptist-view-1/` |
| Calvin on the Weekly Christian Sabbath (1) | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/calvin-on-the-weekly-christian-sabbath-1` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-calvin-on-the-weekly-christian-sabbath-1/` |
| Correspondence | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/correspondence-2` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-correspondence-2/` |
| Edgbaston Reformed Church | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/edgbaston-reformed-church` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-edgbaston-reformed-church/` |
| Forthcoming Events | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/forthcoming-events` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-forthcoming-events/` |
| Book Review: Institutes of Elenctic Theology by Francis Turretin | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/francis-turretin-institutes-of-elenctic-theology` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-francis-turretin-institutes-of-elenctic-theology/` |
| Half-Day Convention in Lewes | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/half-day-convention-in-lewes` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-half-day-convention-in-lewes/` |
| Robust Christianity | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/robust-christianity` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-robust-christianity/` |
| The Development of the Covenant of Grace (2): The Idea of the Covenant (2) | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/the-development-of-the-covenant-of-grace-2-the-idea-of-the-covenant-2` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-the-development-of-the-covenant-of-grace-2-the-idea-of-the-covenant-2/` |
| What Is Calvinism? | `/journal/articles/british-reformed-journal/issue-3-july-september-1993/what-is-calvinism` | `/journal/issue/issue-03/british-reformed-journal-issue-3-july-september-1993-what-is-calvinism/` |
| The Meaning of Baptism with Special Reference to the Baptist View (2) | `/journal/articles/british-reformed-journal/issue-30-april-june-2000/the-meaning-of-baptism-with-special-reference-to-the-baptist-view-2` | `/journal/issue/issue-30/british-reformed-journal-issue-30-april-june-2000-the-meaning-of-baptism-with-special-reference-to-the-baptist-view-2/` |
| The Development of the Doctrine of the Covenant (1) | `/journal/articles/british-reformed-journal/issue-33-july-september-2001/the-development-of-the-doctrine-of-the-covenant-1` | `/journal/issue/issue-33/british-reformed-journal-issue-33-july-september-2001-the-development-of-the-doctrine-of-the-covenant-1/` |
| The Development of the Doctrine of the Covenant (2): The Early Church (1) | `/journal/articles/british-reformed-journal/issue-34-october-december-2001/the-development-of-the-doctrine-of-the-covenant-2-the-early-church-1` | `/journal/issue/issue-34/british-reformed-journal-issue-34-october-december-2001-the-development-of-the-doctrine-of-the-covenant-2-the-early-church-1/` |
| The Development of the Doctrine of the Covenant (3): The Early Church (2) | `/journal/articles/british-reformed-journal/issue-35-autumn-2002/the-development-of-the-doctrine-of-the-covenant-3-the-early-church-2` | `/journal/issue/issue-35/british-reformed-journal-issue-35-autumn-2002-the-development-of-the-doctrine-of-the-covenant-3-the-early-church-2/` |
| The Development of the Doctrine of the Covenant (4): Augustine and Sovereign Grace | `/journal/articles/british-reformed-journal/issue-36-winter-2003/the-development-of-the-doctrine-of-the-covenant-4-augustine-and-sovereign-grace` | `/journal/issue/issue-36/british-reformed-journal-issue-36-winter-2003-the-development-of-the-doctrine-of-the-covenant-4-augustine-and-sovereign-grace/` |
| The Songs of Zion: What Shall the Church Sing? | `/journal/articles/british-reformed-journal/issue-36-winter-2003/the-songs-of-zion-what-shall-the-church-sing` | `/journal/issue/issue-36/british-reformed-journal-issue-36-winter-2003-the-songs-of-zion-what-shall-the-church-sing/` |
| Editorial Book Review: "Righteous by Faith Alone" by Herman Hoeksema | `/journal/articles/british-reformed-journal/issue-37-spring-2003/editorial-book-review-righteous-by-faith-alone-by-herman-hoeksema` | `/journal/issue/issue-37/british-reformed-journal-issue-37-spring-2003-editorial-book-review-righteous-by-faith-alone-by-herman-hoeksema/` |
| Household Baptisms | `/journal/articles/british-reformed-journal/issue-37-spring-2003/household-baptisms` | `/journal/issue/issue-37/british-reformed-journal-issue-37-spring-2003-household-baptisms/` |
| Book Review: "Martyn Lloyd-Jones (1899-1981) and Twentieth-Century Evangelicalism" by John Brencher | `/journal/articles/british-reformed-journal/issue-37-spring-2003/the-controversy-over-exclusive-psalmody-2` | `/journal/issue/issue-37/british-reformed-journal-issue-37-spring-2003-the-controversy-over-exclusive-psalmody-2/` |
| The Development of the Doctrine of the Covenant (5): John of Damascus and the Perichoresis | `/journal/articles/british-reformed-journal/issue-37-spring-2003/the-development-of-the-doctrine-of-the-covenant-4-augustine-and-sovereign-grace-2` | `/journal/issue/issue-37/british-reformed-journal-issue-37-spring-2003-the-development-of-the-doctrine-of-the-covenant-4-augustine-and-sovereign-grace-2/` |
| Giving the Arminian Babel a Shake: The Wesley-Toplady Controversy (1) | `/journal/articles/british-reformed-journal/issue-38-summer-2003/giving-the-arminian-babel-a-shake-the-wesley-toplady-controversy-1` | `/journal/issue/issue-38/british-reformed-journal-issue-38-summer-2003-giving-the-arminian-babel-a-shake-the-wesley-toplady-controversy-1/` |
| The Development of the Doctrine of the Covenant (6): Anselm and the Necessity of the Atonement | `/journal/articles/british-reformed-journal/issue-38-summer-2003/the-development-of-the-doctrine-of-the-covenant-4-augustine-and-sovereign-grace-3` | `/journal/issue/issue-38/british-reformed-journal-issue-38-summer-2003-the-development-of-the-doctrine-of-the-covenant-4-augustine-and-sovereign-grace-3/` |
| Giving the Arminian Babel a Shake: The Wesley-Toplady Controversy (2) | `/journal/articles/british-reformed-journal/issue-39-autumnwinter-2003-2004/giving-the-arminian-babel-a-shake-the-wesley-toplady-controversy-2` | `/journal/issue/issue-39/british-reformed-journal-issue-39-autumnwinter-2003-2004-giving-the-arminian-babel-a-shake-the-wesley-toplady-controversy-2/` |
| The Development of the Doctrine of the Covenant (7): Heinrich Bullinger, the First Covenant Theologian | `/journal/articles/british-reformed-journal/issue-39-autumnwinter-2003-2004/the-development-of-the-doctrine-of-the-covenant-7-heinrich-bullinger-the-first-covenant-theologian` | `/journal/issue/issue-39/british-reformed-journal-issue-39-autumnwinter-2003-2004-the-development-of-the-doctrine-of-the-covenant-7-heinrich-bullinger-the-first-covenant-theologian/` |
| Giving the Arminian Babel a Shake: The Wesley-Toplady Controversy (3) | `/journal/articles/british-reformed-journal/issue-40-spring-2004/giving-the-arminian-babel-a-shake-the-wesley-toplady-controversy-3` | `/journal/issue/issue-40/british-reformed-journal-issue-40-spring-2004-giving-the-arminian-babel-a-shake-the-wesley-toplady-controversy-3/` |
| The Free Offer Issue (1) | `/journal/articles/british-reformed-journal/issue-44-winter-2005/the-free-offer-issue-1` | `/journal/issue/issue-44/british-reformed-journal-issue-44-winter-2005-the-free-offer-issue-1/` |
| Does God Really Desire to Save the Reprobate? (1) | `/journal/articles/british-reformed-journal/issue-45-summer-2006/does-god-really-desire-to-save-the-reprobate` | `/journal/issue/issue-45/british-reformed-journal-issue-45-summer-2006-does-god-really-desire-to-save-the-reprobate/` |
| Does God Really Desire to Save the Reprobate? (2) | `/journal/articles/british-reformed-journal/issue-46-winter-2007/does-god-really-desire-to-save-the-reprobate-2` | `/journal/issue/issue-46/british-reformed-journal-issue-46-winter-2007-does-god-really-desire-to-save-the-reprobate-2/` |
| Editorial Book Review: "The Covenant of God and the Children of Believers" by David Engelsma) | `/journal/articles/british-reformed-journal/issue-46-winter-2007/editorial-covenant-children-a-review-of-the-covenant-of-god-and-the-michael-kimmitt-1-children-of-believers-by-david-engelsma` | `/journal/issue/issue-46/british-reformed-journal-issue-46-winter-2007-editorial-covenant-children-a-review-of-the-covenant-of-god-and-the-michael-kimmitt-1-children-of-believers-by-david-engelsma/` |
| The 1595 Lambeth Articles and the So-called “Calvinist Consensus” (1) | `/journal/articles/british-reformed-journal/issue-46-winter-2007/the-1595-lambeth-articles-and-the-so-called-calvinist-consensus` | `/journal/issue/issue-46/british-reformed-journal-issue-46-winter-2007-the-1595-lambeth-articles-and-the-so-called-calvinist-consensus/` |
| The Free Offer Issue (2) | `/journal/articles/british-reformed-journal/issue-46-winter-2007/the-free-offer-issue-1-2` | `/journal/issue/issue-46/british-reformed-journal-issue-46-winter-2007-the-free-offer-issue-1-2/` |
| Does God Really Desire to Save the Reprobate? (3) | `/journal/articles/british-reformed-journal/issue-47-summer-2007/does-god-really-desire-to-save-the-reprobate-3` | `/journal/issue/issue-47/british-reformed-journal-issue-47-summer-2007-does-god-really-desire-to-save-the-reprobate-3/` |
| Editorial Book Review: "Keeping God’s Covenant" by Herman Hanko and David Engelsma) | `/journal/articles/british-reformed-journal/issue-47-summer-2007/editorial-keeping-gods-covenant-a-review-of-keeping-gods-covenant-by-herman-hanko-and-david-engelsma` | `/journal/issue/issue-47/british-reformed-journal-issue-47-summer-2007-editorial-keeping-gods-covenant-a-review-of-keeping-gods-covenant-by-herman-hanko-and-david-engelsma/` |
| Fundamentalists and the Incorruptible Blood (1) | `/journal/articles/british-reformed-journal/issue-47-summer-2007/fundamentalists-and-the-incorruptible-blood-1` | `/journal/issue/issue-47/british-reformed-journal-issue-47-summer-2007-fundamentalists-and-the-incorruptible-blood-1/` |
| The 1595 Lambeth Articles and the So-called “Calvinist Consensus” (2) | `/journal/articles/british-reformed-journal/issue-47-summer-2007/the-1595-lambeth-articles-and-the-so-called-calvinist-consensus-2` | `/journal/issue/issue-47/british-reformed-journal-issue-47-summer-2007-the-1595-lambeth-articles-and-the-so-called-calvinist-consensus-2/` |
| The Free Offer Issue (3) | `/journal/articles/british-reformed-journal/issue-47-summer-2007/the-free-offer-issue-1-3` | `/journal/issue/issue-47/british-reformed-journal-issue-47-summer-2007-the-free-offer-issue-1-3/` |
| In Grateful Remembrance … (Tribute to Tony Horne, former BRF Secretary) | `/journal/articles/british-reformed-journal/issue-48-winter-2008/fundamentalists-and-the-incorruptible-blood-2-2` | `/journal/issue/issue-48/british-reformed-journal-issue-48-winter-2008-fundamentalists-and-the-incorruptible-blood-2-2/` |
| Fundamentalists and the Incorruptible Blood (2) | `/journal/articles/british-reformed-journal/issue-48-winter-2008/fundamentalists-and-the-incorruptible-blood-2` | `/journal/issue/issue-48/british-reformed-journal-issue-48-winter-2008-fundamentalists-and-the-incorruptible-blood-2/` |
| The 1,000 Years of Revelation 20 (1) | `/journal/articles/british-reformed-journal/issue-48-winter-2008/the-1000-years-of-revelation-20-1` | `/journal/issue/issue-48/british-reformed-journal-issue-48-winter-2008-the-1000-years-of-revelation-20-1/` |
| The Free Offer Issue (4) | `/journal/articles/british-reformed-journal/issue-48-winter-2008/the-free-offer-issue-4` | `/journal/issue/issue-48/british-reformed-journal-issue-48-winter-2008-the-free-offer-issue-4/` |
| Another Look at the 1859 Revival in Ireland (1) | `/journal/articles/british-reformed-journal/issue-50-winterspring-2009/another-look-at-the-1859-revival-in-ireland` | `/journal/issue/issue-50/british-reformed-journal-issue-50-winterspring-2009-another-look-at-the-1859-revival-in-ireland/` |
| Fundamentalists and the "Incorruptible" Blood of Christ (4) | `/journal/articles/british-reformed-journal/issue-50-winterspring-2009/fundamentalists-and-the-incorruptible-blood-4` | `/journal/issue/issue-50/british-reformed-journal-issue-50-winterspring-2009-fundamentalists-and-the-incorruptible-blood-4/` |
| The Free Offer Issue (6) | `/journal/articles/british-reformed-journal/issue-50-winterspring-2009/the-free-offer-issue-6` | `/journal/issue/issue-50/british-reformed-journal-issue-50-winterspring-2009-the-free-offer-issue-6/` |
| Another Look at the 1859 Revival in Ireland (2) | `/journal/articles/british-reformed-journal/issue-51-autumnwinter-2009/another-look-at-the-1859-revival-in-ireland-2` | `/journal/issue/issue-51/british-reformed-journal-issue-51-autumnwinter-2009-another-look-at-the-1859-revival-in-ireland-2/` |
| Calvin Versus Darwin: Anniversaries, Origins and World-Views (1) | `/journal/articles/british-reformed-journal/issue-51-autumnwinter-2009/calvin-versus-darwin-anniversaries-origins-and-world-views-1` | `/journal/issue/issue-51/british-reformed-journal-issue-51-autumnwinter-2009-calvin-versus-darwin-anniversaries-origins-and-world-views-1/` |
| Editorial Book Review: "A Review of The Reformed Faith of John Calvin: The Institutes in Summary" by David J. Engelsma | `/journal/articles/british-reformed-journal/issue-51-autumnwinter-2009/editorial-a-review-of-the-reformed-faith-of-john-calvin-the-institutes-in-summary-by-david-j-engelsma` | `/journal/issue/issue-51/british-reformed-journal-issue-51-autumnwinter-2009-editorial-a-review-of-the-reformed-faith-of-john-calvin-the-institutes-in-summary-by-david-j-engelsma/` |
| Fundamentalists and the Incorruptible Blood (5) | `/journal/articles/british-reformed-journal/issue-51-autumnwinter-2009/fundamentalists-and-the-incorruptible-blood-5` | `/journal/issue/issue-51/british-reformed-journal-issue-51-autumnwinter-2009-fundamentalists-and-the-incorruptible-blood-5/` |
| The Free Offer Issue (7) | `/journal/articles/british-reformed-journal/issue-51-autumnwinter-2009/the-free-offer-issue-7` | `/journal/issue/issue-51/british-reformed-journal-issue-51-autumnwinter-2009-the-free-offer-issue-7/` |
| A Critical Examination of John Piper’s “Christian Hedonism” (1) | `/journal/articles/british-reformed-journal/issue-52-springsummer-2010/a-critical-examination-of-john-pipers-christian-hedonism-1` | `/journal/issue/issue-52/british-reformed-journal-issue-52-springsummer-2010-a-critical-examination-of-john-pipers-christian-hedonism-1/` |
| Calvin Versus Darwin: Anniversaries, Origins and World-Views (2) | `/journal/articles/british-reformed-journal/issue-52-springsummer-2010/calvin-versus-darwin-anniversaries-origins-and-world-views-2` | `/journal/issue/issue-52/british-reformed-journal-issue-52-springsummer-2010-calvin-versus-darwin-anniversaries-origins-and-world-views-2/` |
| The Free Offer Issue (8) | `/journal/articles/british-reformed-journal/issue-52-springsummer-2010/the-free-offer-issue-8` | `/journal/issue/issue-52/british-reformed-journal-issue-52-springsummer-2010-the-free-offer-issue-8/` |
| A Critical Examination of John Piper’s “Christian Hedonism” (2) | `/journal/articles/british-reformed-journal/issue-53-autumnwinter-2010/a-critical-examination-of-john-pipers-christian-hedonism-2` | `/journal/issue/issue-53/british-reformed-journal-issue-53-autumnwinter-2010-a-critical-examination-of-john-pipers-christian-hedonism-2/` |
| Adultery: Does It Break the Marriage Bond? (1) | `/journal/articles/british-reformed-journal/issue-53-autumnwinter-2010/adultery-does-it-break-the-marriage-bond-1` | `/journal/issue/issue-53/british-reformed-journal-issue-53-autumnwinter-2010-adultery-does-it-break-the-marriage-bond-1/` |
| Calvin Versus Darwin: Anniversaries, Origins and World-Views (3) | `/journal/articles/british-reformed-journal/issue-53-autumnwinter-2010/calvin-versus-darwin-anniversaries-origins-and-world-views-3` | `/journal/issue/issue-53/british-reformed-journal-issue-53-autumnwinter-2010-calvin-versus-darwin-anniversaries-origins-and-world-views-3/` |
| Editorial Book Review: Bound to Join by David J Engelsma | `/journal/articles/british-reformed-journal/issue-53-autumnwinter-2010/editorial-book-review-bound-to-join-by-david-j-engelsma` | `/journal/issue/issue-53/british-reformed-journal-issue-53-autumnwinter-2010-editorial-book-review-bound-to-join-by-david-j-engelsma/` |
| Adultery: Does It Break the Marriage Bond? (2) | `/journal/articles/british-reformed-journal/issue-54-springsummer-2011/adultery-does-it-break-the-marriage-bond-2` | `/journal/issue/issue-54/british-reformed-journal-issue-54-springsummer-2011-adultery-does-it-break-the-marriage-bond-2/` |
| Calvin Versus Darwin: Anniversaries, Origins and World-Views (4) | `/journal/articles/british-reformed-journal/issue-54-springsummer-2011/calvin-versus-darwin-anniversaries-origins-and-world-views-4` | `/journal/issue/issue-54/british-reformed-journal-issue-54-springsummer-2011-calvin-versus-darwin-anniversaries-origins-and-world-views-4/` |
| Editorial: Worship | `/journal/articles/british-reformed-journal/issue-54-springsummer-2011/editorial-worship` | `/journal/issue/issue-54/british-reformed-journal-issue-54-springsummer-2011-editorial-worship/` |
| Harold Camping Refuted: The Necessity of Membership in the Church (Institute) (1) | `/journal/articles/british-reformed-journal/issue-54-springsummer-2011/harold-camping-refuted-the-necessity-of-membership-in-the-church-institute-1` | `/journal/issue/issue-54/british-reformed-journal-issue-54-springsummer-2011-harold-camping-refuted-the-necessity-of-membership-in-the-church-institute-1/` |
| Man as Evangelized in Relation to God | `/journal/articles/category/08ujf2ok9h87mh5g7n2ixgwnv92lsw` | `/journal/issue/issue-10/category-08ujf2ok9h87mh5g7n2ixgwnv92lsw/` |
| BRF Family Holiday Conference | `/journal/articles/category/0k1h3d4fk6lbqz73ipvniuteo6mr4p` | `/journal/issue/issue-15/category-0k1h3d4fk6lbqz73ipvniuteo6mr4p/` |
| Correspondence: Praise &amp; Disagreement on Well-Meant Offer | `/journal/articles/category/0mnpge2spk494o8hyg3tn7bm9porpe` | `/journal/issue/issue-11/category-0mnpge2spk494o8hyg3tn7bm9porpe/` |
| Book Review: "A Biblical Theology" by John Owen | `/journal/articles/category/2orjsxyeg1z3ihfoxt9vnvslvkouqf` | `/journal/issue/issue-16/category-2orjsxyeg1z3ihfoxt9vnvslvkouqf/` |
| John Owen Progressive Presbyterian? (1) | `/journal/articles/category/653ygslazpszrscm1scz3mwm35dp5q` | `/journal/issue/issue-16/category-653ygslazpszrscm1scz3mwm35dp5q/` |
| Correspondence: John Owen on Presbyterianism (con't) and Textual Criticism | `/journal/articles/category/6cc16hm3h4xwixuf1qhubp3f671fo8` | `/journal/issue/issue-10/category-6cc16hm3h4xwixuf1qhubp3f671fo8/` |
| Northern Ireland's New Reformed Church | `/journal/articles/category/6ff5yqy0kw8zfu7bjjbt99flloh3f0` | `/journal/issue/issue-15/category-6ff5yqy0kw8zfu7bjjbt99flloh3f0/` |
| Presbyterianism and Independency | `/journal/articles/category/6hq1ghoztkexr9yd79vjjdvxlbowpp` | `/journal/issue/issue-11/category-6hq1ghoztkexr9yd79vjjdvxlbowpp/` |
| Book Review: "75 Years: Our Goodly Heritage Preserved" | `/journal/articles/category/75-years-our-goodly-heritage-preserved` | `/journal/issue/issue-31/category-75-years-our-goodly-heritage-preserved/` |
| Does God Love Everyone? (1) | `/journal/articles/category/75ea3ze4uwp76f9e2zbfku3puzb4j9` | `/journal/issue/issue-15/category-75ea3ze4uwp76f9e2zbfku3puzb4j9/` |
| Correspondence: Disagreement on the Well-Meant Offer | `/journal/articles/category/95sznybjbpt8u723rlbgajeqinofpd` | `/journal/issue/issue-15/category-95sznybjbpt8u723rlbgajeqinofpd/` |
| A Critique of the Trichotomous View of Human Nature (1) | `/journal/articles/category/a-critique-of-the-trichotomous-view-of-human-nature-1` | `/journal/issue/issue-60/category-a-critique-of-the-trichotomous-view-of-human-nature-1/` |
| A Critique of the Trichotomous View of Human Nature (2) | `/journal/articles/category/a-critique-of-the-trichotomous-view-of-human-nature-2` | `/journal/issue/issue-61/category-a-critique-of-the-trichotomous-view-of-human-nature-2/` |
| A Definition of Gospel Preaching: Calvinistic or Arminian? | `/journal/articles/category/a-definition-of-gospel-preaching-calvinistic-or-arminian` | `/journal/issue/issue-59/category-a-definition-of-gospel-preaching-calvinistic-or-arminian/` |
| A Matter of Concern | `/journal/articles/category/a-matter-of-concern-1` | `/journal/issue/issue-24/category-a-matter-of-concern-1/` |
| A Matter of Concern | `/journal/articles/category/a-matter-of-concern-2` | `/journal/issue/issue-25/category-a-matter-of-concern-2/` |
| A Matter of Concern | `/journal/articles/category/a-matter-of-concern` | `/journal/issue/issue-23/category-a-matter-of-concern/` |
| A Matter of Copyrights | `/journal/articles/category/a-matter-of-copyrights` | `/journal/issue/issue-32/category-a-matter-of-copyrights/` |
| A Special Essay for Reformed Ecumenicity: A Covenantal Solution to Controversy | `/journal/articles/category/a-special-essay-for-reformed-ecumenicity-a-covenantal-solution-to-controversy` | `/journal/issue/issue-35/category-a-special-essay-for-reformed-ecumenicity-a-covenantal-solution-to-controversy/` |
| A Visit to Edinburgh | `/journal/articles/category/a-visit-to-edinburgh` | `/journal/issue/issue-08/category-a-visit-to-edinburgh/` |
| A Word of Appreciation.......Rev. Ron Hanko | `/journal/articles/category/a-word-of-appreciationrev-ron-hanko` | `/journal/issue/issue-32/category-a-word-of-appreciationrev-ron-hanko/` |
| Adultery: Does It Break the Marriage Bond? (3) | `/journal/articles/category/adultery-does-it-break-the-marriage-bond-3` | `/journal/issue/issue-55/category-adultery-does-it-break-the-marriage-bond-3/` |
| America's Declining Fundamentalism - A Critical Review | `/journal/articles/category/americas-declining-fundamentalism-a-critical-review` | `/journal/issue/issue-21/category-americas-declining-fundamentalism-a-critical-review/` |
| Amyrauldianism: Historical &amp; Contemporary | `/journal/articles/category/amyrauldianism-historical-contemporary` | `/journal/issue/issue-09/category-amyrauldianism-historical-contemporary/` |
| Anatomy of a Revival (3) | `/journal/articles/category/anatomy-of-a-revival-3` | `/journal/issue/issue-42/category-anatomy-of-a-revival-3/` |
| 'Annual' General Meeting Report | `/journal/articles/category/annual-general-meeting-report` | `/journal/issue/issue-08/category-annual-general-meeting-report/` |
| Apologetics | `/journal/articles/category/apologetics` | `/journal/issue/issue-04/category-apologetics/` |
| Are You an Active Member? | `/journal/articles/category/are-you-an-active-member` | `/journal/issue/issue-34/category-are-you-an-active-member/` |
| Arminianism: The Road to Rome (Augustus Toplady) | `/journal/articles/category/arminianism-the-road-to-rome` | `/journal/issue/issue-07/category-arminianism-the-road-to-rome/` |
| Assurance and Good Works in the Three Forms of Unity | `/journal/articles/category/assurance-and-good-works-in-the-three-forms-of-unity` | `/journal/issue/issue-55/category-assurance-and-good-works-in-the-three-forms-of-unity/` |
| Banned by the Evangelical Times! | `/journal/articles/category/banned-by-the-evangelical-times` | `/journal/issue/issue-64/category-banned-by-the-evangelical-times/` |
| Baptism: Its Mode (4) Acts of the Apostles | `/journal/articles/category/baptism-its-mode-4-acts-of-the-apostles` | `/journal/issue/issue-09/category-baptism-its-mode-4-acts-of-the-apostles/` |
| Profile of a Presbyterian Minister John Kennedy of Dingwall "Spurgeon of the North" | `/journal/articles/category/bnurmsqki1i6yo3bzeolsjz5headtz` | `/journal/issue/issue-11/category-bnurmsqki1i6yo3bzeolsjz5headtz/` |
| Book Review: A Watered Garden by Gertrude Hoeksema | `/journal/articles/category/book-review-1` | `/journal/issue/issue-08/category-book-review-1/` |
| Book Review | `/journal/articles/category/book-review-2` | `/journal/issue/issue-25/category-book-review-2/` |
| Book Review: "John Owen's Trinitarian Theology" by Carl Trueman | `/journal/articles/category/book-review-3` | `/journal/issue/issue-30/category-book-review-3/` |
| Book Review: "Joy Unspeakable" by Martin Loyd-Jones | `/journal/articles/category/book-review-article` | `/journal/issue/issue-63/category-book-review-article/` |
| Book Review: "Federal Vision" by David J. Engelsma | `/journal/articles/category/book-review-federal-vision` | `/journal/issue/issue-56/category-book-review-federal-vision/` |
| Book Review: God Is Impassible and Impassioned by Rob Lister | `/journal/articles/category/book-review-god-is-impassible-and-impassioned` | `/journal/issue/issue-76/category-book-review-god-is-impassible-and-impassioned/` |
| Book Review: Nolan's Inquiry into the Integrity of the Received Text | `/journal/articles/category/book-review-nolans-inquiry-into-the-integrity-of-the-received-text` | `/journal/issue/issue-09/category-book-review-nolans-inquiry-into-the-integrity-of-the-received-text/` |
| Book Review: "Portraits of Faithful Saints" by Herman Hanko | `/journal/articles/category/book-review-portraits-of-faithful-saints` | `/journal/issue/issue-32/category-book-review-portraits-of-faithful-saints/` |
| Book Review: The Reading and Preaching of the Scriptures, vol.5 | `/journal/articles/category/book-review-the-reading-and-preaching-of-the-scriptures-vol5` | `/journal/issue/issue-42/category-book-review-the-reading-and-preaching-of-the-scriptures-vol5/` |
| Book Review: "Reformed Confessions" by James T. Dennison | `/journal/articles/category/book-review` | `/journal/issue/issue-61/category-book-review/` |
| Book Review: "Making Shipwreck of the Faith: Evangelicals &amp; Roman Catholics Together" by Kevin Reed | `/journal/articles/category/book-reviews-1-g9nem` | `/journal/issue/issue-22/category-book-reviews-1-g9nem/` |
| Book Review: "The Five Points of Calvinism" by William Parks | `/journal/articles/category/book-reviews-1` | `/journal/issue/issue-22/category-book-reviews-1/` |
| Book Reviews regarding psalmody | `/journal/articles/category/book-reviews-2` | `/journal/issue/issue-26/category-book-reviews-2/` |
| Book Review: "The Extent of the Atonement" by G. Michael Thomas | `/journal/articles/category/book-reviews-3-de9rl` | `/journal/issue/issue-27/category-book-reviews-3-de9rl/` |
| Book Review: "Jesus Christ KING of the Church" by James Moir Porteus | `/journal/articles/category/book-reviews-3` | `/journal/issue/issue-27/category-book-reviews-3/` |
| Book Reviews: Particular Grace by Abraham Kuyper &amp; Redeem the Time by Steve Griffiths | `/journal/articles/category/book-reviews-particular-grace-by-abraham-kuyper-redeem-the-time-by-steve-griffiths` | `/journal/issue/issue-35/category-book-reviews-particular-grace-by-abraham-kuyper-redeem-the-time-by-steve-griffiths/` |
| Book Reviews | `/journal/articles/category/book-reviews` | `/journal/issue/issue-05/category-book-reviews/` |
| British Reformed Fellowship Family Conferences | `/journal/articles/category/british-reformed-fellowship-family-conferences` | `/journal/issue/issue-05/category-british-reformed-fellowship-family-conferences/` |
| Correspondence | `/journal/articles/category/c` | `/journal/issue/issue-16/category-c/` |
| Calvin on the Weekly Sabbath (2) | `/journal/articles/category/calvin-on-the-weekly-sabbath-2` | `/journal/issue/issue-04/category-calvin-on-the-weekly-sabbath-2/` |
| Calvinism and Preaching (3) 'Limited' Atonement | `/journal/articles/category/calvinism-and-preaching-3-limited-atonement` | `/journal/issue/issue-04/category-calvinism-and-preaching-3-limited-atonement/` |
| Calvinism and Preaching (4) Irresistible Grace | `/journal/articles/category/calvinism-and-preaching-4-irresistible-grace` | `/journal/issue/issue-05/category-calvinism-and-preaching-4-irresistible-grace/` |
| Calvinism and Preaching (5) Perseverance of the Saints | `/journal/articles/category/calvinism-and-preaching-5-perseverance-of-the-saints` | `/journal/issue/issue-06/category-calvinism-and-preaching-5-perseverance-of-the-saints/` |
| Castlewellan 1998 BRF Conference REPORT | `/journal/articles/category/castlewellan-1998-brf-conference-report` | `/journal/issue/issue-24/category-castlewellan-1998-brf-conference-report/` |
| Cefn Lea, Wales BRF Conference 2000 Report | `/journal/articles/category/cefn-lea-wales-brf-conference-2000-report` | `/journal/issue/issue-31/category-cefn-lea-wales-brf-conference-2000-report/` |
| Chairman's Remarks | `/journal/articles/category/chairmans-remarks-1` | `/journal/issue/issue-34/category-chairmans-remarks-1/` |
| Chairman's Remarks (3) | `/journal/articles/category/chairmans-remarks-3` | `/journal/issue/issue-35/category-chairmans-remarks-3/` |
| Children, Church and the Lord's Day | `/journal/articles/category/children-church-and-the-lords-day` | `/journal/issue/issue-04/category-children-church-and-the-lords-day/` |
| Churches of a Locality | `/journal/articles/category/churche` | `/journal/issue/issue-12/category-churche/` |
| Circumcision: Initiatory Rite of the O.T. Church | `/journal/articles/category/circumcision-initiatory-rite-of-the-ot-church` | `/journal/issue/issue-30/category-circumcision-initiatory-rite-of-the-ot-church/` |
| Closing the Door on Open Theism (1): Omniscience Versus Predictability | `/journal/articles/category/closing-the-door-on-open-theism-1-omniscience-versus-predictability` | `/journal/issue/issue-60/category-closing-the-door-on-open-theism-1-omniscience-versus-predictability/` |
| Closing the Door on Open Theism: Open Theism’s Assault on the Attributes of God (2) | `/journal/articles/category/closing-the-door-on-open-theism-open-theisms-assault-on-the-attributes-of-god-2` | `/journal/issue/issue-61/category-closing-the-door-on-open-theism-open-theisms-assault-on-the-attributes-of-god-2/` |
| Closing the Door on Open Theism: Open Theism’s Assault on the Attributes of God (3) | `/journal/articles/category/closing-the-door-on-open-theism-open-theisms-assault-on-the-attributes-of-god-3` | `/journal/issue/issue-62/category-closing-the-door-on-open-theism-open-theisms-assault-on-the-attributes-of-god-3/` |
| Common Grace and the Christian Institute | `/journal/articles/category/common-grace-and-the-christian-institute` | `/journal/issue/issue-75/category-common-grace-and-the-christian-institute/` |
| Coping In Times Of Spiritual Declension | `/journal/articles/category/coping-in-times-of-spiritual-declension` | `/journal/issue/issue-06/category-coping-in-times-of-spiritual-declension/` |
| Correspondence | `/journal/articles/category/correspondence-1` | `/journal/issue/issue-05/category-correspondence-1/` |
| Correspondence: Hyper-Calvinism, Revival &amp; Baptism | `/journal/articles/category/correspondence-2` | `/journal/issue/issue-06/category-correspondence-2/` |
| Correspondence: Reformed Faith in Phillipines \| Our Heritage | `/journal/articles/category/correspondence-3` | `/journal/issue/issue-07/category-correspondence-3/` |
| Correspondence | `/journal/articles/category/correspondence-4` | `/journal/issue/issue-08/category-correspondence-4/` |
| Correspondence | `/journal/articles/category/correspondence-5` | `/journal/issue/issue-09/category-correspondence-5/` |
| Correspondence: Christian Institute; Remembering Thirty Years BRJ | `/journal/articles/category/correspondence-christian-institute-remembering-thirty-years-brj` | `/journal/issue/issue-76/category-correspondence-christian-institute-remembering-thirty-years-brj/` |
| Correspondence: God's Tender Mercies (continued) | `/journal/articles/category/correspondence-gods-tender-mercies-continued` | `/journal/issue/issue-20/category-correspondence-gods-tender-mercies-continued/` |
| Correspondence: Those Hebrew Vowel Points Again | `/journal/articles/category/correspondence-those-hebrew-vowel-points-again` | `/journal/issue/issue-21/category-correspondence-those-hebrew-vowel-points-again/` |
| Correspondence | `/journal/articles/category/correspondence` | `/journal/issue/issue-04/category-correspondence/` |
| Critical Review of "Worship in Spirit and Truth" (John Frame) - The De-Regulation of the Regulative Principle? | `/journal/articles/category/critical-review-of-worship-in-spirit-and-truth-john-frame-the-de-regulation-of-the-regulative-principle` | `/journal/issue/issue-20/category-critical-review-of-worship-in-spirit-and-truth-john-frame-the-de-regulation-of-the-regulative-principle/` |
| D. A. Carson's Difficult Doctrine of the Love of God | `/journal/articles/category/d-a-carsons-difficult-doctrine-of-the-love-of-god` | `/journal/issue/issue-59/category-d-a-carsons-difficult-doctrine-of-the-love-of-god/` |
| Book Review: "Saved by Grace" by Ronald Cammenga &amp; Ron Hanko | `/journal/articles/category/d1j0j6wblcdafxbja7pcn9pv90ymwp` | `/journal/issue/issue-13/category-d1j0j6wblcdafxbja7pcn9pv90ymwp/` |
| Decline of Reformation Calvinism in 19th Cent. Scotland Part 3 : REARGUARD | `/journal/articles/category/decline-of-reformation-calvinism-in-19th-cent-scotland-part-3-rearguard` | `/journal/issue/issue-24/category-decline-of-reformation-calvinism-in-19th-cent-scotland-part-3-rearguard/` |
| Decline of Reformation Calvinism in 19th Cent. Scotland Part 4: Watchmen and Watchword | `/journal/articles/category/decline-of-reformation-calvinism-in-19th-cent-scotland-part-4-watchmen-and-watchword` | `/journal/issue/issue-25/category-decline-of-reformation-calvinism-in-19th-cent-scotland-part-4-watchmen-and-watchword/` |
| Decline of Reformation Calvinism in 19th Cent. Scotland Part Two: The Serpent Cometh - Hath God said? | `/journal/articles/category/decline-of-reformation-calvinism-in-19th-cent-scotland-part-two-the-serpent-cometh-hath-god-said` | `/journal/issue/issue-23/category-decline-of-reformation-calvinism-in-19th-cent-scotland-part-two-the-serpent-cometh-hath-god-said/` |
| Decline of Reformation Calvinism in 19th Cent. Scotland | `/journal/articles/category/decline-of-reformation-calvinism-in-19th-cent-scotland` | `/journal/issue/issue-22/category-decline-of-reformation-calvinism-in-19th-cent-scotland/` |
| Development of the Reformation under Zwingli and a Discussion of his Teaching on the Lord's Supper (2) | `/journal/articles/category/development-of-the-reformation-under-zwingli-and-a-discussion-of-his-teaching-on-the-lords-supper-2` | `/journal/issue/issue-07/category-development-of-the-reformation-under-zwingli-and-a-discussion-of-his-teaching-on-the-lords-supper-2/` |
| Development of the Reformation under Zwingli and a Discussion of His Teaching on the Lord's Supper | `/journal/articles/category/development-of-the-reformation-under-zwingli-and-a-discussion-of-his-teaching-on-the-lords-supper` | `/journal/issue/issue-06/category-development-of-the-reformation-under-zwingli-and-a-discussion-of-his-teaching-on-the-lords-supper/` |
| Distinctives of the Reformed Faith as Emphasised by the British Reformed Fellowship | `/journal/articles/category/distinctives-of-the-reformed-faith-as-emphasised-by-the-british-reformed-fellowship` | `/journal/issue/issue-04/category-distinctives-of-the-reformed-faith-as-emphasised-by-the-british-reformed-fellowship/` |
| Do I have Broccoli in my Teeth? | `/journal/articles/category/do-i-have-broccoli-in-my-teeth` | `/journal/issue/issue-35/category-do-i-have-broccoli-in-my-teeth/` |
| Does God Love Everyone? (2) | `/journal/articles/category/do` | `/journal/issue/issue-16/category-do/` |
| Dordrecht: Fortress of the Canons | `/journal/articles/category/dordrecht-fortress-of-the-canons` | `/journal/issue/issue-28/category-dordrecht-fortress-of-the-canons/` |
| Edited Half Away | `/journal/articles/category/edited-half-away` | `/journal/issue/issue-25/category-edited-half-away/` |
| Editorial | `/journal/articles/category/editorial-1` | `/journal/issue/issue-22/category-editorial-1/` |
| Editorial | `/journal/articles/category/editorial-2` | `/journal/issue/issue-35/category-editorial-2/` |
| Editorial: A Double-Minded God Unstable in All His Ways (1) | `/journal/articles/category/editorial-a-double-minded-god-unstable-in-all-his-ways` | `/journal/issue/issue-57/category-editorial-a-double-minded-god-unstable-in-all-his-ways/` |
| Editorial: Hyper-Calvinist! (1) | `/journal/articles/category/editorial-hyper-calvinist-1` | `/journal/issue/issue-59/category-editorial-hyper-calvinist-1/` |
| Editorial: Hyper-Calvinist! (2) | `/journal/articles/category/editorial-hyper-calvinist-2` | `/journal/issue/issue-60/category-editorial-hyper-calvinist-2/` |
| Editorial: Hyper-Calvinist! (3) | `/journal/articles/category/editorial-hyper-calvinist-3` | `/journal/issue/issue-61/category-editorial-hyper-calvinist-3/` |
| Editorial: Hyper-Calvinist! (4) | `/journal/articles/category/editorial-hyper-calvinist-4` | `/journal/issue/issue-62/category-editorial-hyper-calvinist-4/` |
| Editorial: Hyper-Calvinist! (5) | `/journal/articles/category/editorial-hyper-calvinist-5` | `/journal/issue/issue-63/category-editorial-hyper-calvinist-5/` |
| Editorial: Hyper-Calvinist! (6) | `/journal/articles/category/editorial-hyper-calvinist-6` | `/journal/issue/issue-64/category-editorial-hyper-calvinist-6/` |
| Editorial: It's Too Complicated! | `/journal/articles/category/editorial-its-too-complicated` | `/journal/issue/issue-73/category-editorial-its-too-complicated/` |
| Editorial: More Loving Than God? (1) | `/journal/articles/category/editorial-more-loving-than-god-1` | `/journal/issue/issue-75/category-editorial-more-loving-than-god-1/` |
| Editorial: More Loving Than God? (2) | `/journal/articles/category/editorial-more-loving-than-god-2` | `/journal/issue/issue-76/category-editorial-more-loving-than-god-2/` |
| Editorial: More Loving Than God? (3) | `/journal/articles/category/editorial-more-loving-than-god-3` | `/journal/issue/issue-77/category-editorial-more-loving-than-god-3/` |
| Editorial - More on Baptism (3) | `/journal/articles/category/editorial-more-on-baptism-3` | `/journal/issue/issue-42/category-editorial-more-on-baptism-3/` |
| Editorial: Righteous by Faith Alone | `/journal/articles/category/editorial-righteous-by-faith-alone` | `/journal/issue/issue-37/category-editorial-righteous-by-faith-alone/` |
| Editorial: The Exceeding Greatness of God’s Power to Believers | `/journal/articles/category/editorial-the-exceeding-greatness-of-gods-power-to-believers` | `/journal/issue/issue-74/category-editorial-the-exceeding-greatness-of-gods-power-to-believers/` |
| Editorial: The Fight for the Reformed Faith | `/journal/articles/category/editorial-the-fight-for-the-reformed-faith` | `/journal/issue/issue-09/category-editorial-the-fight-for-the-reformed-faith/` |
| Book Review: "Scent From Heaven" by Timothy Cross | `/journal/articles/category/ekbrfry3tccxogw4i7l6e3drposedk` | `/journal/issue/issue-10/category-ekbrfry3tccxogw4i7l6e3drposedk/` |
| Evangelicalism: The New Roman Catholicism? | `/journal/articles/category/evangelicalism-the-new-roman-catholicism` | `/journal/issue/issue-60/category-evangelicalism-the-new-roman-catholicism/` |
| Evangelism: A Reformed Debate | `/journal/articles/category/evangelism-a-reformed-debate` | `/journal/issue/issue-22/category-evangelism-a-reformed-debate/` |
| Family Holiday Conference at Galashiels in Scotland *With Pictures* | `/journal/articles/category/family-holiday-conference-at-galashiels-in-scotland` | `/journal/issue/issue-08/category-family-holiday-conference-at-galashiels-in-scotland/` |
| Forum Response: John Owen Re-Presbyterianism (1) | `/journal/articles/category/for` | `/journal/issue/issue-12/category-for/` |
| John Owen Re-Presbyterianised (Part) | `/journal/articles/category/forum-1` | `/journal/issue/issue-13/category-forum-1/` |
| Forum: Cornelius Van Til; Paradox &amp; Contradictions (2) | `/journal/articles/category/forum-cornelius-van-til-paradox-contradictions` | `/journal/issue/issue-27/category-forum-cornelius-van-til-paradox-contradictions/` |
| Forum: God DIRECTLY at work Graciously IN the Reprobate? | `/journal/articles/category/forum-god-directly-at-work-graciously-in-the-reprobate` | `/journal/issue/issue-22/category-forum-god-directly-at-work-graciously-in-the-reprobate/` |
| FORUM: More on Process Theology &amp; the Absolute God | `/journal/articles/category/forum-more-on-process-theology-the-absolute-god` | `/journal/issue/issue-24/category-forum-more-on-process-theology-the-absolute-god/` |
| Forum: Process Theology &amp; The Absolute God | `/journal/articles/category/forum-process-theology-the-absolute-god` | `/journal/issue/issue-23/category-forum-process-theology-the-absolute-god/` |
| FORUM : Response - John Owen "Re-Presbyterianised" | `/journal/articles/category/forum-response` | `/journal/issue/issue-14/category-forum-response/` |
| Forum : The Lord blessing the Infants | `/journal/articles/category/forum-the-lord-blessing-the-infants` | `/journal/issue/issue-21/category-forum-the-lord-blessing-the-infants/` |
| Forum: BRF/PRC position on common grace, well-meant offer, etc | `/journal/articles/category/forum` | `/journal/issue/issue-18/category-forum/` |
| Further Objections to the Free Offer | `/journal/articles/category/further-objections-to-the-free-offer` | `/journal/issue/issue-08/category-further-objections-to-the-free-offer/` |
| God's Promise Demands Infant Baptism | `/journal/articles/category/gods-promise-demands-infant-baptism` | `/journal/issue/issue-75/category-gods-promise-demands-infant-baptism/` |
| God’s Saving Will in the New Testament (1) | `/journal/articles/category/gods-saving-will-in-the-new-testament-1` | `/journal/issue/issue-77/category-gods-saving-will-in-the-new-testament-1/` |
| Guest Editorial Book Review: "Contending for the Faith" by Herman Hanko | `/journal/articles/category/guest-editorial` | `/journal/issue/issue-55/category-guest-editorial/` |
| Half-Day Convention in Morley on 18th September | `/journal/articles/category/half-day-convention-in-morley-on-18th-september` | `/journal/issue/issue-04/category-half-day-convention-in-morley-on-18th-september/` |
| Harold Camping Refuted: The Necessity of Membership in the Church (Institute) (2) | `/journal/articles/category/harold-camping-refuted-the-necessity-of-membership-in-the-church-institute-2` | `/journal/issue/issue-55/category-harold-camping-refuted-the-necessity-of-membership-in-the-church-institute-2/` |
| House-Churchism: An Ecclesiastical Panacea or Poison? (1) | `/journal/articles/category/house-churchism-an-ecclesiastical-panacea-or-poison-1` | `/journal/issue/issue-56/category-house-churchism-an-ecclesiastical-panacea-or-poison-1/` |
| House-Churchism: An Ecclesiastical Panacea or Poison? (4) | `/journal/articles/category/house-churchism-an-ecclesiastical-panacea-or-poison-4` | `/journal/issue/issue-76/category-house-churchism-an-ecclesiastical-panacea-or-poison-4/` |
| Human Responsibility | `/journal/articles/category/human-responsibility` | `/journal/issue/issue-04/category-human-responsibility/` |
| Hung All Round with Massive Calvinistic Armour | `/journal/articles/category/hung` | `/journal/issue/issue-18/category-hung/` |
| Book Review: "REVIVAL AND REVIVALISM: The Making and Marring of American Evangelicalism" by Iain H. Murray | `/journal/articles/category/i1r2g87t7t53dl64wniu6ir8gumh4w` | `/journal/issue/issue-11/category-i1r2g87t7t53dl64wniu6ir8gumh4w/` |
| The Place of the Confession in the Local Church | `/journal/articles/category/i5i3jx4p73t3no0l68tee6usqk7rbh` | `/journal/issue/issue-13/category-i5i3jx4p73t3no0l68tee6usqk7rbh/` |
| Immersionism Not a Biblical Dogma | `/journal/articles/category/immersionism-not-a-biblical-dogma` | `/journal/issue/issue-30/category-immersionism-not-a-biblical-dogma/` |
| In Defence of Our Reformed Heritage | `/journal/articles/category/in-defence-of-our-reformed-heritage` | `/journal/issue/issue-24/category-in-defence-of-our-reformed-heritage/` |
| JESUS THE MESSIAH AS PROPHESIED BY MOSES | `/journal/articles/category/jesus-the-messiah-as-prophesied-by-moses` | `/journal/issue/issue-14/category-jesus-the-messiah-as-prophesied-by-moses/` |
| Jireh Chapel, Lewes, East Sussex | `/journal/articles/category/jireh-chapel-lewes-east-sussex` | `/journal/issue/issue-05/category-jireh-chapel-lewes-east-sussex/` |
| Two Contrary Wills in God? The "All" Whom God Wills to Save | `/journal/articles/category/john-knox` | `/journal/issue/issue-23/category-john-knox/` |
| John Owen Bulwark against Arminianism PART II | `/journal/articles/category/john-owen-bulwark-against-arminianism-part-ii` | `/journal/issue/issue-17/category-john-owen-bulwark-against-arminianism-part-ii/` |
| John Owen Progressive Presbyterian? (2) | `/journal/articles/category/john-owen-progressive-presbyterian` | `/journal/issue/issue-17/category-john-owen-progressive-presbyterian/` |
| Keeping the Covenant: Some Thoughts on Christian Education | `/journal/articles/category/keeping-the-covenant` | `/journal/issue/issue-14/category-keeping-the-covenant/` |
| Circumcision and Baptism | `/journal/articles/category/kp99u253ph35w5s5kinnd3u22kbx4o` | `/journal/issue/issue-12/category-kp99u253ph35w5s5kinnd3u22kbx4o/` |
| Land of Revivals: Wales in Religious and Historical Perspective | `/journal/articles/category/land-of-revivals-wales-in-religious-and-historical-perspective` | `/journal/issue/issue-20/category-land-of-revivals-wales-in-religious-and-historical-perspective/` |
| Letter From the Editor | `/journal/articles/category/letter-from-the-editor` | `/journal/issue/issue-36/category-letter-from-the-editor/` |
| Letter to the BRF: Request for day of fasting | `/journal/articles/category/letter-to-the-brf` | `/journal/issue/issue-56/category-letter-to-the-brf/` |
| Letter to the Editor: Disagreement on church membership | `/journal/articles/category/letter-to-the-editor` | `/journal/issue/issue-55/category-letter-to-the-editor/` |
| Correspondence re The Forgotten Pink | `/journal/articles/category/lvpfforg9y1bmrpi6t1pvw6xxgxlaz` | `/journal/issue/issue-18/category-lvpfforg9y1bmrpi6t1pvw6xxgxlaz/` |
| Martin Luther and God's Saving Righteousness (1) | `/journal/articles/category/martin-luther-and-gods-saving-righteousness-1` | `/journal/issue/issue-67/category-martin-luther-and-gods-saving-righteousness-1/` |
| Michael Kimmit: In Grateful Remembrance | `/journal/articles/category/michael-kimmit-in-grateful-remembrance` | `/journal/issue/issue-64/category-michael-kimmit-in-grateful-remembrance/` |
| The Westminster Standards the Gospel Offer | `/journal/articles/category/mom4wxb4e2wg09h0js7avgteuzx2td-llyjf` | `/journal/issue/issue-10/category-mom4wxb4e2wg09h0js7avgteuzx2td-llyjf/` |
| Baptism: Its Mode (5) - Epistles and Revelation | `/journal/articles/category/mom4wxb4e2wg09h0js7avgteuzx2td` | `/journal/issue/issue-10/category-mom4wxb4e2wg09h0js7avgteuzx2td/` |
| New Editor for the Journal | `/journal/articles/category/new-editor-for-the-journal` | `/journal/issue/issue-08/category-new-editor-for-the-journal/` |
| No Private Interpretation? An Old and Neglected Doctrine Reaffirmed | `/journal/articles/category/no-private-interpretation-an-old-and-neglected-doctrine-reaffirmed` | `/journal/issue/issue-35/category-no-private-interpretation-an-old-and-neglected-doctrine-reaffirmed/` |
| Not So Sure with Mr Spurgeon | `/journal/articles/category/not-so-sure-with-mr-spurgeon` | `/journal/issue/issue-14/category-not-so-sure-with-mr-spurgeon/` |
| Book Review: "WALKING WITH JESUS: Milestones in the Life of Christ" by Timothy Cross | `/journal/articles/category/o73wxjewmevxi07fsl6g9k2g0o9h5g` | `/journal/issue/issue-12/category-o73wxjewmevxi07fsl6g9k2g0o9h5g/` |
| Of Communion With God the Father, Son and Holy Ghost (1) | `/journal/articles/category/of-communion-with-god-the-father-son-and-holy-ghost-1` | `/journal/issue/issue-61/category-of-communion-with-god-the-father-son-and-holy-ghost-1/` |
| Of communion With God the Father, Son and Holy Ghost (2) | `/journal/articles/category/of-communion-with-god-the-father-son-and-holy-ghost-2` | `/journal/issue/issue-63/category-of-communion-with-god-the-father-son-and-holy-ghost-2/` |
| Of communion With God the Father, Son and Holy Ghost (3) | `/journal/articles/category/of-communion-with-god-the-father-son-and-holy-ghost-3` | `/journal/issue/issue-64/category-of-communion-with-god-the-father-son-and-holy-ghost-3/` |
| Of Psalms, Battle-axes and Burnt Cakes | `/journal/articles/category/of-psalms-battle-axes-and-burnt-cakes` | `/journal/issue/issue-33/category-of-psalms-battle-axes-and-burnt-cakes/` |
| Our Ancient Heritage | `/journal/articles/category/our-ancient-heritage` | `/journal/issue/issue-06/category-our-ancient-heritage/` |
| Paedobaptism and Circumcision | `/journal/articles/category/paedobaptism-and-circumcision` | `/journal/issue/issue-29/category-paedobaptism-and-circumcision/` |
| Personal Reflections on the 2010 BRF Conference | `/journal/articles/category/personal-reflections-on-the-2010-brf-conference` | `/journal/issue/issue-55/category-personal-reflections-on-the-2010-brf-conference/` |
| Preaching the True Gospel Properly | `/journal/articles/category/preaching-the-true-gospel-properly` | `/journal/issue/issue-09/category-preaching-the-true-gospel-properly/` |
| Presbyterian Scotland: A Self Assessment | `/journal/articles/category/presbyterian-scotland-a-self-assessment` | `/journal/issue/issue-08/category-presbyterian-scotland-a-self-assessment/` |
| Book Review: "Princeton Seminary Vol. 1 : Faith &amp; Learning" by David Calhoun | `/journal/articles/category/princeton-seminary-vol-1-faith-learning` | `/journal/issue/issue-21/category-princeton-seminary-vol-1-faith-learning/` |
| Psalms and Hymns? | `/journal/articles/category/psalms-and-hymns` | `/journal/issue/issue-26/category-psalms-and-hymns/` |
| Pure Words, Preserved Words: The Doctrine of Providential Preservation | `/journal/articles/category/pure-words-preserved-words-the-doctrine-of-providential-preservation` | `/journal/issue/issue-08/category-pure-words-preserved-words-the-doctrine-of-providential-preservation/` |
| Renée: (born again) Duchess of Ferrara | `/journal/articles/category/rene-born-again-duchess-of-ferrara` | `/journal/issue/issue-31/category-rene-born-again-duchess-of-ferrara/` |
| Review: A New Hearing for the Authorised Version by Theodore Letis | `/journal/articles/category/review-a-new-hearing-for-the-authorised-version-by-theodore-letis` | `/journal/issue/issue-20/category-review-a-new-hearing-for-the-authorised-version-by-theodore-letis/` |
| Review and Appreciation: "For Thy Truth's Sake" by Herman Hanko | `/journal/articles/category/review-and-appreciation-for-thy-truths-sake` | `/journal/issue/issue-31/category-review-and-appreciation-for-thy-truths-sake/` |
| Review: British Reformed Fellowship Family Conference 2014 | `/journal/articles/category/review-british-reformed-fellowship-family-conference-2014` | `/journal/issue/issue-62/category-review-british-reformed-fellowship-family-conference-2014/` |
| Revivalist Propaganda &amp; The Cause of Truth in Wales | `/journal/articles/category/revivalist-propaganda-the-cause-of-truth-in-wales-1` | `/journal/issue/issue-22/category-revivalist-propaganda-the-cause-of-truth-in-wales-1/` |
| Revivalist Propaganda &amp; The Cause of Truth in Wales - Part 1 | `/journal/articles/category/revivalist-propaganda-the-cause-of-truth-in-wales` | `/journal/issue/issue-21/category-revivalist-propaganda-the-cause-of-truth-in-wales/` |
| Secondary Issue Syndrome | `/journal/articles/category/secondary-issue-syndrome` | `/journal/issue/issue-24/category-secondary-issue-syndrome/` |
| In Defence of Controversy | `/journal/articles/category/sqgn767lpz21hzfrk3a4oe66nyy0j6` | `/journal/issue/issue-18/category-sqgn767lpz21hzfrk3a4oe66nyy0j6/` |
| Stealing for the Glory of God | `/journal/articles/category/stealing-for-the-glory-of-god` | `/journal/issue/issue-35/category-stealing-for-the-glory-of-god/` |
| Still Water Revival: For the Third Reformation? | `/journal/articles/category/still-water-revival-for-the-third-reformation` | `/journal/issue/issue-27/category-still-water-revival-for-the-third-reformation/` |
| Tell Me Why I Don't Like Mondays | `/journal/articles/category/tell-me-why-i-dont-like-mondays` | `/journal/issue/issue-35/category-tell-me-why-i-dont-like-mondays/` |
| The Reformed View of Babtism | `/journal/articles/category/the-2` | `/journal/issue/issue-15/category-the-2/` |
| The Antiquity of Infant &amp; Household Baptisms | `/journal/articles/category/the-antiquity-of-infant-household-baptisms` | `/journal/issue/issue-32/category-the-antiquity-of-infant-household-baptisms/` |
| The Apotheosis of Man in Evangelical Church Worship | `/journal/articles/category/the-apostheosis-of-man-in-evangelical-church-worship` | `/journal/issue/issue-64/category-the-apostheosis-of-man-in-evangelical-church-worship/` |
| The Baptist System UnScriptural and UnReformed Part 4 | `/journal/articles/category/the-baptist-system-unscriptural-and-unreformed-part-4` | `/journal/issue/issue-32/category-the-baptist-system-unscriptural-and-unreformed-part-4/` |
| The Baptist System UnScriptural &amp; UnReformed Part 2 | `/journal/articles/category/the-baptist-system-unscriptural-unreformed-part-2` | `/journal/issue/issue-30/category-the-baptist-system-unscriptural-unreformed-part-2/` |
| The Baptist System UnScriptural &amp; UnReformed Part 3 | `/journal/articles/category/the-baptist-system-unscriptural-unreformed-part-3` | `/journal/issue/issue-31/category-the-baptist-system-unscriptural-unreformed-part-3/` |
| The Baptist System UnScriptural &amp; UnReformed | `/journal/articles/category/the-baptist-system-unscriptural-unreformed` | `/journal/issue/issue-29/category-the-baptist-system-unscriptural-unreformed/` |
| The Biblical Doctrine of Psalmody | `/journal/articles/category/the-biblical-doctrine-of-psalmody-1` | `/journal/issue/issue-26/category-the-biblical-doctrine-of-psalmody-1/` |
| The Blessed Name "Jesus" | `/journal/articles/category/the-blessed-name-jesus` | `/journal/issue/issue-01/category-the-blessed-name-jesus/` |
| The Coming of Elijah | `/journal/articles/category/the-coming-of-elijah` | `/journal/issue/issue-41/category-the-coming-of-elijah/` |
| The Decline of American Presbyterianism | `/journal/articles/category/the-decline-of-american-presbyterianism` | `/journal/issue/issue-27/category-the-decline-of-american-presbyterianism/` |
| The Destructive Teaching of Hypo-Calvinism in Common Grace Scripturally Exposed | `/journal/articles/category/the-destructive-teaching-of-hypo-calvinism-in-common-grace-scripturally-exposed` | `/journal/issue/issue-73/category-the-destructive-teaching-of-hypo-calvinism-in-common-grace-scripturally-exposed/` |
| The Development Of The Covenant Of Grace (3) The Covenant A Bond Of Friendship | `/journal/articles/category/the-development-of-the-covenant-of-grace-3-the-covenant-a-bond-of-friendship` | `/journal/issue/issue-05/category-the-development-of-the-covenant-of-grace-3-the-covenant-a-bond-of-friendship/` |
| The Doctrine of Scripture | `/journal/articles/category/the-doctr` | `/journal/issue/issue-18/category-the-doctr/` |
| The English Delegation to the Synod of Dordt | `/journal/articles/category/the-english-delegation-to-the-synod-of-dordt` | `/journal/issue/issue-28/category-the-english-delegation-to-the-synod-of-dordt/` |
| The Decline of Reformation Calvinism in 19th Cent. Scotland Part Five The Erosion of Biblical Psalmody in Scots Presbyterianism | `/journal/articles/category/the-erosion-of-biblical-psalmody-in-scots-presbyterianism` | `/journal/issue/issue-27/category-the-erosion-of-biblical-psalmody-in-scots-presbyterianism/` |
| The Fascinating History They Didn't Tell Us at School Part 3 | `/journal/articles/category/the-fascinating-history-they-didnt-tell-us-at-school-part-2-8acza` | `/journal/issue/issue-08/category-the-fascinating-history-they-didnt-tell-us-at-school-part-2-8acza/` |
| The Fascinating History They Didn't Tell Us at School Part 2 | `/journal/articles/category/the-fascinating-history-they-didnt-tell-us-at-school-part-2` | `/journal/issue/issue-07/category-the-fascinating-history-they-didnt-tell-us-at-school-part-2/` |
| The Fascinating History They Didn't Tell Us At School: Part 1 | `/journal/articles/category/the-fascinating-history-they-didnt-tell-us-at-school` | `/journal/issue/issue-06/category-the-fascinating-history-they-didnt-tell-us-at-school/` |
| The Fight for the Reformed Faith | `/journal/articles/category/the-fight` | `/journal/issue/issue-16/category-the-fight/` |
| The Forgotten Pink | `/journal/articles/category/the-forgotten-pink` | `/journal/issue/issue-17/category-the-forgotten-pink/` |
| The Geneva Theses (1649): A Recently Uncovered Jewel | `/journal/articles/category/the-geneva-theses-1649-a-recently-uncovered-jewel` | `/journal/issue/issue-62/category-the-geneva-theses-1649-a-recently-uncovered-jewel/` |
| The Historicity, Integrity and Inspiration of the Book of Job (1) | `/journal/articles/category/the-historicity-integrity-and-inspiration-of-the-book-of-job-1` | `/journal/issue/issue-57/category-the-historicity-integrity-and-inspiration-of-the-book-of-job-1/` |
| The Historicity, Integrity and Inspiration of the Book of Job (2) | `/journal/articles/category/the-historicity-integrity-and-inspiration-of-the-book-of-job-2` | `/journal/issue/issue-59/category-the-historicity-integrity-and-inspiration-of-the-book-of-job-2/` |
| The Image of God and the Responsibility of Man | `/journal/articles/category/the-image-of-god-and-the-responsibility-of-man` | `/journal/issue/issue-77/category-the-image-of-god-and-the-responsibility-of-man/` |
| The Inspiration of Scripture in Historic Orthodoxy &amp; in Modern Bible Translations | `/journal/articles/category/the-inspiration-of-scripture-in-historic-orthodoxy-in-modern-bible-translations` | `/journal/issue/issue-07/category-the-inspiration-of-scripture-in-historic-orthodoxy-in-modern-bible-translations/` |
| The Love of God | `/journal/articles/category/the-love-of-god` | `/journal/issue/issue-06/category-the-love-of-god/` |
| The Modern Peter-Pans | `/journal/articles/category/the-modern-peter-pans` | `/journal/issue/issue-34/category-the-modern-peter-pans/` |
| The Pastoral Character of the Canons of Dordt | `/journal/articles/category/the-pastoral-character-of-the-canons-of-dordt` | `/journal/issue/issue-28/category-the-pastoral-character-of-the-canons-of-dordt/` |
| The Reality of Wrath: Towards a True Understanding of God and the Gospel | `/journal/articles/category/the-reality-of-wrath-towards-a-true-understanding-of-god-and-the-gospel` | `/journal/issue/issue-33/category-the-reality-of-wrath-towards-a-true-understanding-of-god-and-the-gospel/` |
| The Reformed Church in the Philippines | `/journal/articles/category/the-refor` | `/journal/issue/issue-15/category-the-refor/` |
| Book Review: The Church’s Hope, Vol. 1 | `/journal/articles/category/the-reformed-family-authoritative-content-of-the-gospel-rhnp4-hx2r6-kfef6` | `/journal/issue/issue-74/category-the-reformed-family-authoritative-content-of-the-gospel-rhnp4-hx2r6-kfef6/` |
| A Report on the 2022 BRF Conference | `/journal/articles/category/the-reformed-family-authoritative-content-of-the-gospel-rhnp4-hx2r6` | `/journal/issue/issue-74/category-the-reformed-family-authoritative-content-of-the-gospel-rhnp4-hx2r6/` |
| House-Churchism: An Ecclesiastical Panacea or Poison? (3) | `/journal/articles/category/the-reformed-family-authoritative-content-of-the-gospel-rhnp4` | `/journal/issue/issue-74/category-the-reformed-family-authoritative-content-of-the-gospel-rhnp4/` |
| The Reformed Family: Authoritative Content of the Gospel | `/journal/articles/category/the-reformed-family-authoritative-content-of-the-gospel` | `/journal/issue/issue-74/category-the-reformed-family-authoritative-content-of-the-gospel/` |
| The Reformed Family: Parents and Children | `/journal/articles/category/the-reformed-family-parents-and-children` | `/journal/issue/issue-75/category-the-reformed-family-parents-and-children/` |
| The Reformed Life and World View - What is it? | `/journal/articles/category/the-reformed-life-and-world-view-what-is-it` | `/journal/issue/issue-04/category-the-reformed-life-and-world-view-what-is-it/` |
| The Reformed View of Baptism (2) Its Mode | `/journal/articles/category/the-reformed-view-of-baptism-2-its-mode` | `/journal/issue/issue-07/category-the-reformed-view-of-baptism-2-its-mode/` |
| The Reformed View of Baptism (3): It's Mode (Continued) | `/journal/articles/category/the-reformed-view-of-baptism-3-its-mode-continued-1` | `/journal/issue/issue-08/category-the-reformed-view-of-baptism-3-its-mode-continued-1/` |
| The Reformed View of Baptism | `/journal/articles/category/the-reformed-view-of-baptism` | `/journal/issue/issue-06/category-the-reformed-view-of-baptism/` |
| The Resurrection of a French Heresy: Joshua De La Place's Denial of the Immediate Imputation of Adam's Sin to His Posterity (1) | `/journal/articles/category/the-resurrection-of-a-french-heresy-joshua-de-la-places-denial-of-the-immediate-imputation-of-adams-sin-to-his-posterity-1` | `/journal/issue/issue-56/category-the-resurrection-of-a-french-heresy-joshua-de-la-places-denial-of-the-immediate-imputation-of-adams-sin-to-his-posterity-1/` |
| The Scriptural Presentation of God's Hatred | `/journal/articles/category/the-scriptural-presentation-of-gods-hatred` | `/journal/issue/issue-42/category-the-scriptural-presentation-of-gods-hatred/` |
| THE SUBJECTS OF BABTISM | `/journal/articles/category/the-subjects-of-babtism` | `/journal/issue/issue-14/category-the-subjects-of-babtism/` |
| The Sufficiency &amp; Inspiration of Holy Scripture: Which Translation | `/journal/articles/category/the-sufficiency-inspiration-of-holy-scripture` | `/journal/issue/issue-05/category-the-sufficiency-inspiration-of-holy-scripture/` |
| The Synod of Dordt | `/journal/articles/category/the-synod-of-dordt` | `/journal/issue/issue-28/category-the-synod-of-dordt/` |
| The Three Waves of Charismatic Christianity | `/journal/articles/category/the-three-waves-of-charismatic-christianity` | `/journal/issue/issue-63/category-the-three-waves-of-charismatic-christianity/` |
| The Westminster Confession compared with the Three Forms of Unity | `/journal/articles/category/the-westminster-confession` | `/journal/issue/issue-30/category-the-westminster-confession/` |
| The Fight For The Reformed Faith (2): John Kennedy of Dingwall | `/journal/articles/category/the` | `/journal/issue/issue-10/category-the/` |
| Unbiblical Divorce and Adulterous Remarriage: A Scandal | `/journal/articles/category/unbiblical-divorce-and-adulterous-remarriage-a-scandal` | `/journal/issue/issue-76/category-unbiblical-divorce-and-adulterous-remarriage-a-scandal/` |
| Book Review: "Hyper - Evangelism: Another Gospel" by John Kennedy of Dingwall | `/journal/articles/category/urmtpo0ly59otbxhpeqqbik2p5pyaq` | `/journal/issue/issue-12/category-urmtpo0ly59otbxhpeqqbik2p5pyaq/` |
| Book Review: "DIMENSIONS OF ETERNAL LOVE" by William Huntington | `/journal/articles/category/w6tkusdye0c7rnbp5e6a27p6jmqrkx` | `/journal/issue/issue-11/category-w6tkusdye0c7rnbp5e6a27p6jmqrkx/` |
| What About Israel? (1) | `/journal/articles/category/what-about-israel-1` | `/journal/issue/issue-56/category-what-about-israel-1/` |
| What Good are They [Creeds] Today? | `/journal/articles/category/what-good-are-they-today` | `/journal/issue/issue-07/category-what-good-are-they-today/` |
| WHO are the Wicked and the Righteous in Scripture? (1) | `/journal/articles/category/who-are-the-wicked-and-the-righteous-in-scripture` | `/journal/issue/issue-31/category-who-are-the-wicked-and-the-righteous-in-scripture/` |
| WHO are the Wicked &amp; the Righteous in Scripture? (2) | `/journal/articles/category/who-are-the-wicked-the-righteous-in-scripture` | `/journal/issue/issue-32/category-who-are-the-wicked-the-righteous-in-scripture/` |
| WHO Seduced our Fathers away from Psalmody? ISAAC WATTS UNMASKED | `/journal/articles/category/who-seduced-our-fathers-away-from-psalmody-isaac-watts-unmasked` | `/journal/issue/issue-26/category-who-seduced-our-fathers-away-from-psalmody-isaac-watts-unmasked/` |
| Why We Sing Psalms | `/journal/articles/category/why-we-sing-psalms` | `/journal/issue/issue-06/category-why-we-sing-psalms/` |
| Words of Inspiration: John Burgeon on bible translations | `/journal/articles/category/words-of-inspiration` | `/journal/issue/issue-05/category-words-of-inspiration/` |
| Zion Independent Chapel, Morley, Near Leeds | `/journal/articles/category/zion-independent-chapel-morley-near-leeds` | `/journal/issue/issue-04/category-zion-independent-chapel-morley-near-leeds/` |
| Correspondence | `/journal/articles/ka9sgrb88n732chw5pcrzgn22rg32j` | `/journal/issue/issue-23/ka9sgrb88n732chw5pcrzgn22rg32j/` |
| Correspondence: A praise and a criticism of the BRJ | `/journal/articles/pjytv0yealc8aitq690yzwddfyg77d` | `/journal/issue/issue-12/pjytv0yealc8aitq690yzwddfyg77d/` |
| Correspondence | `/journal/articles/pyllmp83l7mjmdbg985n7cfxlsx3n8` | `/journal/issue/issue-17/pyllmp83l7mjmdbg985n7cfxlsx3n8/` |
| Correspondence: Controversy in the BRF | `/journal/articles/smkf6x9nfas8c54j74mmmcn76l8pxf` | `/journal/issue/issue-32/smkf6x9nfas8c54j74mmmcn76l8pxf/` |

## Literature

| Entry | Old URL | Route |
| --- | --- | --- |
| Keeping God's Covenant | `/literature/books-a-pamphlets/books/keeping-gods-covenant` | `/literature/books-a-pamphlets-books-keeping-gods-covenant/` |
| The Five Points of Calvinism | `/literature/books-a-pamphlets/books/the-five-points-of-calvinism` | `/literature/books-a-pamphlets-books-the-five-points-of-calvinism/` |
| The Reformed Worldview | `/literature/books-a-pamphlets/books/the-reformed-worldview` | `/literature/books-a-pamphlets-books-the-reformed-worldview/` |
| The Work of the Holy Spirit | `/literature/books-a-pamphlets/books/the-work-of-the-holy-spirit` | `/literature/books-a-pamphlets-books-the-work-of-the-holy-spirit/` |
| Baptism: Meaning, Mode &amp; Subject | `/literature/books-a-pamphlets/pamphlets/baptism-meaning-mode-a-subject` | `/literature/books-a-pamphlets-pamphlets-baptism-meaning-mode-a-subject/` |
| Union With Christ | `/literature/category/be-ye-holy-2g2e3-j4w2g` | `/literature/category-be-ye-holy-2g2e3-j4w2g/` |
| Behold, I Come Quickly | `/literature/category/be-ye-holy-2g2e3` | `/literature/category-be-ye-holy-2g2e3/` |
| Be Ye Holy | `/literature/category/be-ye-holy` | `/literature/category-be-ye-holy/` |
| BRF News Alert (archive) | `/literature/category/brf-news-alert-archive` | `/literature/category-brf-news-alert-archive/` |
| Ye Are My Witnesses | `/literature/category/ye-are-my-witnesses` | `/literature/category-ye-are-my-witnesses/` |

## Archived — in the repository, not published

These entries keep their content in the repository and in version control,
and no route publishes them. They are absent from the journal index, the
RSS feed and — when it is built — the search index, because every consumer
of the journal collection filters with `isPublishedArticle` from
`src/lib/routes.ts`: a journal article needs an issue number.

| Entry | Old URL | Route |
| --- | --- | --- |
| Editorial: On Controversy | `/journal/articles/category/editorial` | *not published* — no issue number |
| Recap: Evolutionism's Effect on Education | `/blog-/category/recap-evolutionisms-effect-on-education` | *not published* — no issue number |
| Upcoming: BRJ 76 - the 30th Anniversary Issue | `/blog-/category/upcoming-brj-76-the-30th-anniversary-issue` | *not published* — no issue number |
| Welcome to the British Reformed Journal Editor's Blog | `/blog-/category/welcome-to-the-british-reformed-journal-editors-blog` | *not published* — no issue number |

The three blog posts and `Editorial: On Controversy` are archived by
decision: the blog is not part of the new site, and the editorial has no
issue to belong to.

## Conferences

| Entry | Old URL | Route |
| --- | --- | --- |
| 1990: "Marriage and the Family" (Colwyn Bay, Aug., Wales) | `/conference/category/1990-marriage-and-the-family-colwyn-bay-aug-wales` | `/conferences/1990/` |
| 1992: "The Covenant of Grace" (Bangor, N. Ireland, 15-22 Aug.) | `/conference/category/1992-the-covenant-of-grace-bangor-n-ireland-15-22-aug` | `/conferences/1992/` |
| 1994: "Sovereign Grace" (Galasheils, Scotland, 30 July-6 Aug.) | `/conference/category/1994-sovereign-grace-galasheils-scotland-30-july-6-aug` | `/conferences/1994/` |
| 1996: "The Church" (Ashburnham, England, 27 July-3 Aug.) | `/conference/category/1996-the-church-ashburnham-england-27-july-3-aug` | `/conferences/1996/` |
| 1998: "The Last Things" (Castlewellan, N. Ireland, 25 July-1 Aug.) | `/conference/category/1998-the-last-things-castlewellan-n-ireland-25-july-1-aug` | `/conferences/1998/` |
| 2000: "The Kingdom of God" (Cefn Lea, Wales, 22-29 July,) | `/conference/category/2000-the-kingdom-of-god-cefn-lea-wales-22-29-july` | `/conferences/2000/` |
| 2002: "Assurance" (Castlewellan, N. Ireland, 20-27 July) | `/conference/category/2002-assurance-castlewellan-n-ireland-20-27-july` | `/conferences/2002/` |
| 2003 Mini Conference: "The Antithesis" (Ballymena, N Ireland, 5-6 Dec.) | `/conference/category/2003-mini-conference-the-antithesis-ballymena-n-ireland-5-6-dec` | `/conferences/2003/` |
| 2004: "Keeping God’s Covenant" (High Leigh, England, 13-20 Aug.) | `/conference/category/2004-keeping-gods-covenant-high-leigh-england-13-20-aug` | `/conferences/2004/` |
| 2006: "The Five Points of Calvinism" (Cloverly Hall, England, 5-12 Aug.) | `/conference/category/2006-the-five-points-of-calvinism-cloverly-hall-england-5-12-aug` | `/conferences/2006/` |
| 2008: "The Work of the Holy Spirit" (The Share Centre, N. Ireland, 25 July-1 Aug.) | `/conference/category/2008-the-work-of-the-holy-spirit-the-share-centre-n-ireland-25-july-1-aug` | `/conferences/2008/` |
| 2010: "The Word of God for our Generation" (Hebron Hall Christian Centre, Wales, 7-14 Aug.) | `/conference/category/2010-the-word-of-god-for-our-generation-hebron-hall-christian-centre-wales-7-14-aug` | `/conferences/2010/` |
| Behold, I Come Quickly: The Reformed, Biblical Truth of the End | `/conference/category/2016-behold-i-come-quickly-the-reformed-biblical-truth-of-the-end` | `/conferences/2016/` |
| The Reformed Family—According to the Word of God | `/conference/category/2018-wales-topic-the-family` | `/conferences/2018/` |
| Union with Jesus Christ | `/conference/category/2020-union-with-jesus-christ-castlewellan-northern-ireland-22-18-july` | `/conferences/2022/` |
| Then Comes the End: The Reformed Doctrine of Eschatology | `/conference/category/then-comes-the-end-the-reformed-doctrine-of-eschatology-england-2024` | `/conferences/2024/` |
| A Review of the 2010 BRF Conference | `/conference/category/a-review-of-the-2010-brf-conference` | `/conferences/2010/` |
| Impressions of the British Reformed Fellowship Family Holiday Conference High Leigh, Hertfordshire, 13-20 August 2004 | `/conference/category/impressions-of-the-british-reformed-fellowship-family-holiday-conference-high-leigh-hertfordshire-13-20-august-2004` | `/conferences/category-impressions-of-the-british-reformed-fellowship-family-holiday-conference-high-leigh-hertfordshire-13-20-august-2004/` |
| Review 1, Lori Schipper | `/conference/category/review-1-lori-schipper` | `/conferences/category-review-1-lori-schipper/` |
| Review 2, Anna Huizinga | `/conference/category/review-2-anna-huizinga` | `/conferences/category-review-2-anna-huizinga/` |
| Review of 2006 BRF Family Conference | `/conference/category/review-of-2006-brf-family-conference` | `/conferences/2006/` |
| “Then Comes the End: The Reformed Doctrine of Eschatology” | `/conference/category/then-comes-the-end-the-reformed-doctrine-of-eschatology-england-2024` | `/conferences/2024/` |
| 2026: Knowing God (Castlewellan Castle, Northern Ireland; 1-8 August) | `/conference/category/zfrb9l2o5na6zn5rl9jvmcgbuu18mp` | `/conferences/2026/` |

A conference with a year of 0 is a review with no conference year. It has
no page under `/conferences/0/` — that URL is not published, and nothing
links to it.

## Podcasts

| Entry | Old URL | Route |
| --- | --- | --- |
| 1 The Reformed World and Life View | `/podcast/category/1-the-reformed-world-and-life-view` | `/podcasts/category-1-the-reformed-world-and-life-view/` |
| 1992:1 The Source of the Covenant in the God Triune | `/podcast/category/1992-1` | `/podcasts/category-1992-1/` |
| 1992:2 The Covenant with Adam, a Covenant of Works | `/podcast/category/1992-2` | `/podcasts/category-1992-2/` |
| 1992:3 The Cosmic Character of the Covenant | `/podcast/category/1992-3` | `/podcasts/category-1992-3/` |
| 1992:4 The Covenant Children of Abraham | `/podcast/category/19924-the-covenant-children-of-abraham` | `/podcasts/category-19924-the-covenant-children-of-abraham/` |
| 1992:5 The Covenant Calling of the Antithetical Life | `/podcast/category/19925-the-covenant-calling-of-the-antithetical-life` | `/podcasts/category-19925-the-covenant-calling-of-the-antithetical-life/` |
| 1992:6 The Covenant as a Pattern for Marriage | `/podcast/category/19926-the-covenant-as-a-pattern-for-marriage` | `/podcasts/category-19926-the-covenant-as-a-pattern-for-marriage/` |
| 1992:7 The Training and Rearing of Covenant Children | `/podcast/category/19927-the-training-and-rearing-of-covenant-children` | `/podcasts/category-19927-the-training-and-rearing-of-covenant-children/` |
| 1994:1 Sovereign Grace and Predestination | `/podcast/category/19941-sovereign-grace-and-predestination` | `/podcasts/category-19941-sovereign-grace-and-predestination/` |
| 1994:2 Sovereign Grace and The Cross of Christ | `/podcast/category/19942-sovereign-grace-and-the-cross-of-christ` | `/podcasts/category-19942-sovereign-grace-and-the-cross-of-christ/` |
| 1994:3 Sovereign Grace and The Preaching of the Gospel | `/podcast/category/19943-sovereign-grace-and-the-preaching-of-the-gospel` | `/podcasts/category-19943-sovereign-grace-and-the-preaching-of-the-gospel/` |
| 1994:4 Sovereign Grace and The Development of Sin | `/podcast/category/19944-sovereign-grace-and-the-development-of-sin` | `/podcasts/category-19944-sovereign-grace-and-the-development-of-sin/` |
| 1994:5 Sovereign Grace and Application of Salvation | `/podcast/category/19945-sovereign-grace-and-application-of-salvation` | `/podcasts/category-19945-sovereign-grace-and-application-of-salvation/` |
| 1994:6 Sovereign Grace and Circumstances of Life | `/podcast/category/19946-sovereign-grace-and-circumstances-of-life` | `/podcasts/category-19946-sovereign-grace-and-circumstances-of-life/` |
| 1996:1 The Church: Elected in Christ | `/podcast/category/19961-the-church-elected-in-christ` | `/podcasts/category-19961-the-church-elected-in-christ/` |
| 1996:2 The Church: Gathered by the Gospel | `/podcast/category/19962-the-church-gathered-by-the-gospel` | `/podcasts/category-19962-the-church-gathered-by-the-gospel/` |
| 1996:3 The Church: Its Nature | `/podcast/category/19963-the-church-its-nature` | `/podcasts/category-19963-the-church-its-nature/` |
| 1996:5 The Church: Its Marks | `/podcast/category/19965-the-church-its-marks` | `/podcasts/category-19965-the-church-its-marks/` |
| 1996:6 The Church: Its Sacraments | `/podcast/category/19966-the-church-its-sacraments` | `/podcasts/category-19966-the-church-its-sacraments/` |
| 1998:1 The Idea of the World's End | `/podcast/category/19981-the-idea-of-the-worlds-end` | `/podcasts/category-19981-the-idea-of-the-worlds-end/` |
| 1998:2 The Millenium | `/podcast/category/19982-the-millenium` | `/podcasts/category-19982-the-millenium/` |
| 1998:3 The Signs of Christ's Return | `/podcast/category/19983-the-signs-of-christs-return` | `/podcasts/category-19983-the-signs-of-christs-return/` |
| 1998:4 Christ's Return | `/podcast/category/19984-christs-return` | `/podcasts/category-19984-christs-return/` |
| 1998:5 The Great Judgment Day | `/podcast/category/19985-the-great-judgment-day` | `/podcasts/category-19985-the-great-judgment-day/` |
| 1998:6 Our Calling with Respect to Christ's Coming | `/podcast/category/19986-our-calling-with-respect-to-christs-coming` | `/podcasts/category-19986-our-calling-with-respect-to-christs-coming/` |
| 2 The Organic Development of Sin | `/podcast/category/2-the-organic-development-of-sin` | `/podcasts/category-2-the-organic-development-of-sin/` |
| 2000:1 The Nature of the Kingdom | `/podcast/category/20001-the-nature-of-the-kingdom` | `/podcasts/category-20001-the-nature-of-the-kingdom/` |
| 2000:2 The Coming of the Kingdom in History | `/podcast/category/20002-the-coming-of-the-kingdom-in-history` | `/podcasts/category-20002-the-coming-of-the-kingdom-in-history/` |
| 2000:3 The Kingdom and the Church | `/podcast/category/20003-the-kingdom-and-the-church` | `/podcasts/category-20003-the-kingdom-and-the-church/` |
| 2000:4 The Kingdom, Gospel and Law | `/podcast/category/20004-the-kingdom-gospel-and-law` | `/podcasts/category-20004-the-kingdom-gospel-and-law/` |
| 2000:5 The Kingdom and Civil Government | `/podcast/category/20005-the-kingdom-and-civil-government` | `/podcasts/category-20005-the-kingdom-and-civil-government/` |
| 2000:6 The Life of the Kingdom | `/podcast/category/20006-the-life-of-the-kingdom` | `/podcasts/category-20006-the-life-of-the-kingdom/` |
| 2002:1 Assurance, Gods Will for All His People | `/podcast/category/20021-assurance-gods-will-for-all-his-people` | `/podcasts/category-20021-assurance-gods-will-for-all-his-people/` |
| 2002:2 Assurance and Election | `/podcast/category/20022-assurance-and-election` | `/podcasts/category-20022-assurance-and-election/` |
| 2002:3 Assurance and the Holy Spirit | `/podcast/category/20023-assurance-and-the-holy-spirit` | `/podcasts/category-20023-assurance-and-the-holy-spirit/` |
| 2002:4 Assurance and the Holy Life | `/podcast/category/20024-assurance-and-the-holy-life` | `/podcasts/category-20024-assurance-and-the-holy-life/` |
| 2002:5 Assurance and the Believers Struggle with Doubt | `/podcast/category/20025-assurance-and-the-believers-struggle-with-doubt` | `/podcasts/category-20025-assurance-and-the-believers-struggle-with-doubt/` |
| 2002:6 Assurance and its Benefits | `/podcast/category/20026-assurance-and-its-benefits` | `/podcasts/category-20026-assurance-and-its-benefits/` |
| 2003:1 The Idea of the Antithesis | `/podcast/category/20031-the-idea-of-the-antithesis` | `/podcasts/category-20031-the-idea-of-the-antithesis/` |
| 2003:2 The Antithesis and the Truth | `/podcast/category/20032-the-antithesis-and-the-truth` | `/podcasts/category-20032-the-antithesis-and-the-truth/` |
| 2003:3 The Antithesis and the World | `/podcast/category/20033-the-antithesis-and-the-world` | `/podcasts/category-20033-the-antithesis-and-the-world/` |
| 2004:1 The Covenant We Must Keep | `/podcast/category/20041-the-covenant-we-must-keep` | `/podcasts/category-20041-the-covenant-we-must-keep/` |
| 2004:2 Keeping God's Covenant in the Church | `/podcast/category/20042-keeping-gods-covenant-in-the-church` | `/podcasts/category-20042-keeping-gods-covenant-in-the-church/` |
| 2004:3 Keeping God's Covenant in Marriage | `/podcast/category/20043-keeping-gods-covenant-in-marriage` | `/podcasts/category-20043-keeping-gods-covenant-in-marriage/` |
| 2004:4 Keeping God's Covenant in the Home | `/podcast/category/20044-keeping-gods-covenant-in-the-home` | `/podcasts/category-20044-keeping-gods-covenant-in-the-home/` |
| 2004:5 Keeping God's Covenant and the Exercise of Discipline | `/podcast/category/20045-keeping-gods-covenant-and-the-exercise-of-discipline` | `/podcasts/category-20045-keeping-gods-covenant-and-the-exercise-of-discipline/` |
| 2004:6 Keeping God's Covenant and the Antithetical Life | `/podcast/category/20046-keeping-gods-covenant-and-the-antithetical-life` | `/podcasts/category-20046-keeping-gods-covenant-and-the-antithetical-life/` |
| 2006:1 The History of Calvinism | `/podcast/category/20061-the-history-of-calvinism` | `/podcasts/category-20061-the-history-of-calvinism/` |
| 2006:2 Sovereign Predestination | `/podcast/category/20062-sovereign-predestination` | `/podcasts/category-20062-sovereign-predestination/` |
| 2006:3 Particular Redemption | `/podcast/category/20063-particular-redemption` | `/podcasts/category-20063-particular-redemption/` |
| 2006:4 Total Depravity | `/podcast/category/20064-total-depravity` | `/podcasts/category-20064-total-depravity/` |
| 2006:5 Irresistible Grace | `/podcast/category/20065-irresistible-grace` | `/podcasts/category-20065-irresistible-grace/` |
| 2006:6 Preservation of the Saints | `/podcast/category/20066-preservation-of-the-saints` | `/podcasts/category-20066-preservation-of-the-saints/` |
| 2008:1 The Person of the Holy Spirit | `/podcast/category/20081-the-person-of-the-holy-spirit` | `/podcasts/category-20081-the-person-of-the-holy-spirit/` |
| 2008:2 The Outpouring of the Holy Spirit | `/podcast/category/20082-the-outpouring-of-the-holy-spirit` | `/podcasts/category-20082-the-outpouring-of-the-holy-spirit/` |
| 2010 Lord's Day Sermon: Cleanse Yourselves as God's Covenant Children | `/podcast/category/2010-lords-day-sermon-cleanse-yourselves-as-gods-covenant-children` | `/podcasts/category-2010-lords-day-sermon-cleanse-yourselves-as-gods-covenant-children/` |
| 2010 Lord's Day Sermon: The Unbreakable Scripture | `/podcast/category/2010-lords-day-sermon-the-unbreakable-scripture` | `/podcasts/category-2010-lords-day-sermon-the-unbreakable-scripture/` |
| 2012 Introduction: Declaring God's Glory Among the Gentiles | `/podcast/category/2012-introduction-declaring-gods-glory-among-the-gentiles` | `/podcasts/category-2012-introduction-declaring-gods-glory-among-the-gentiles/` |
| 2012 Lord's Day Sermon: By the Spirit of the Lord | `/podcast/category/2012-lords-day-sermon-by-the-spirit-of-the-lord` | `/podcasts/category-2012-lords-day-sermon-by-the-spirit-of-the-lord/` |
| 2012 Lord's Day Sermon: The Martyr Church's Witness to the Ascended Lord | `/podcast/category/2012-lords-day-sermon-the-martyr-churchs-witness-to-the-ascended-lord` | `/podcasts/category-2012-lords-day-sermon-the-martyr-churchs-witness-to-the-ascended-lord/` |
| 2012 Special Lecture: Mission Work: Message and Methods | `/podcast/category/2012-special-lecture-mission-work-message-and-methods` | `/podcasts/category-2012-special-lecture-mission-work-message-and-methods/` |
| 2012:1 The Divine Calling to Witness | `/podcast/category/20121-the-divine-calling-to-witness` | `/podcasts/category-20121-the-divine-calling-to-witness/` |
| 2012:2 The Content of the Witness | `/podcast/category/20122-the-content-of-the-witness` | `/podcasts/category-20122-the-content-of-the-witness/` |
| 2012:3 The Official Witness of the Church | `/podcast/category/20123-the-official-witness-of-the-church` | `/podcasts/category-20123-the-official-witness-of-the-church/` |
| 2012:4 The Personal Witness by the Word | `/podcast/category/20124-the-personal-witness-by-the-word` | `/podcasts/category-20124-the-personal-witness-by-the-word/` |
| 2012:5 The Personal Witness of a Godly Life | `/podcast/category/20125-the-personal-witness-of-a-godly-life` | `/podcasts/category-20125-the-personal-witness-of-a-godly-life/` |
| 2012:6 The Manner of a Christian Witness | `/podcast/category/20126-the-manner-of-a-christian-witness` | `/podcasts/category-20126-the-manner-of-a-christian-witness/` |
| 2014 Introduction: Zealous of Good Works | `/podcast/category/2014-introduction-zealous-of-good-works` | `/podcasts/category-2014-introduction-zealous-of-good-works/` |
| 2014 Lord's Day Sermon: Only the Holy Shall Inherit the Kingdom | `/podcast/category/2014-lords-day-sermon-only-the-holy-shall-inherit-the-kingdom` | `/podcasts/category-2014-lords-day-sermon-only-the-holy-shall-inherit-the-kingdom/` |
| 2014 Lord's Day Sermon: The Calling to Work Out Our Own Salvation | `/podcast/category/2014-lords-day-sermon-the-calling-to-work-out-our-own-salvation` | `/podcasts/category-2014-lords-day-sermon-the-calling-to-work-out-our-own-salvation/` |
| 2014 Special Lecture: A Scottish Classic on Sanctification: James Fraser of Alness' 'Explication' of Romans 6:1-8:4 | `/podcast/category/2014-special-lecture-a-scottish-classic-on-sanctification-james-fraser-of-alness-explication-of-romans-61-84` | `/podcasts/category-2014-special-lecture-a-scottish-classic-on-sanctification-james-fraser-of-alness-explication-of-romans-61-84/` |
| 2014 Special Lecture: John Knox: Scotland's Reformer | `/podcast/category/2014-special-lecture-john-knox-scotlands-reformer` | `/podcasts/category-2014-special-lecture-john-knox-scotlands-reformer/` |
| 2014:1 The Divine Work of Sanctification | `/podcast/category/20141-the-divine-work-of-sanctification` | `/podcasts/category-20141-the-divine-work-of-sanctification/` |
| 2014:2 Sanctification and Justification: Relation and Differences | `/podcast/category/20142-sanctification-and-justification-relation-and-differences` | `/podcasts/category-20142-sanctification-and-justification-relation-and-differences/` |
| 2014:3 The Role of the Law in Sanctification | `/podcast/category/20143-the-role-of-the-law-in-sanctification` | `/podcasts/category-20143-the-role-of-the-law-in-sanctification/` |
| 2014:4 The Imperfection of Sanctification in This Life | `/podcast/category/20144-the-imperfection-of-sanctification-in-this-life` | `/podcasts/category-20144-the-imperfection-of-sanctification-in-this-life/` |
| 2014:5 The Threat of Antinomianism | `/podcast/category/20145-the-threat-of-antinomianism` | `/podcasts/category-20145-the-threat-of-antinomianism/` |
| 2014:6 The Victorious Christian Life | `/podcast/category/20146-the-victorious-christian-life` | `/podcasts/category-20146-the-victorious-christian-life/` |
| 3 The Abolition of Truth | `/podcast/category/3-the-abolition-of-truth` | `/podcasts/category-3-the-abolition-of-truth/` |
| 3 The Holy Spirit and the Covenant of Grace | `/podcast/category/3-the-holy-spirit-and-the-covenant-of-grace` | `/podcasts/category-3-the-holy-spirit-and-the-covenant-of-grace/` |
| 4 The Holy Spirit as the Spirit of Truth | `/podcast/category/4-the-holy-spirit-as-the-spirit-of-truth` | `/podcasts/category-4-the-holy-spirit-as-the-spirit-of-truth/` |
| 4 The Reformed Believer and Money | `/podcast/category/4-the-reformed-believer-and-money` | `/podcasts/category-4-the-reformed-believer-and-money/` |
| 5 The Holy Spirit and Assurance | `/podcast/category/5-the-holy-spirit-and-assurance` | `/podcasts/category-5-the-holy-spirit-and-assurance/` |
| 5 The Sexual Revolution | `/podcast/category/5-the-sexual-revolution` | `/podcasts/category-5-the-sexual-revolution/` |
| 6 The Holy Spirit and the Church | `/podcast/category/6-the-holy-spirit-and-the-church` | `/podcasts/category-6-the-holy-spirit-and-the-church/` |
| 6 Towards a One-World Government | `/podcast/category/6-towards-a-one-world-government` | `/podcasts/category-6-towards-a-one-world-government/` |
| 7 Special Lecture on Charismaticism | `/podcast/category/7-special-lecture-on-charismaticism` | `/podcasts/category-7-special-lecture-on-charismaticism/` |
| 1996:4 The Church: Its Institutional Form | `/podcast/category/the-church-its-institutional-form` | `/podcasts/category-the-church-its-institutional-form/` |

## Pages

| Entry | Old URL | Route |
| --- | --- | --- |
| Introduction (folded) | `/about-us` | `/about/#aims-objectives` |
| Editor's Blog (folded) | `/blog` | *not published* |
| Books & Pamphlets | `/books-pamphlets` | `/books-pamphlets` |
| Articles | `/brj-articles` | `/brj-articles` |
| Conferences | `/conferences` | `/conferences` |
| Doctrinal Basis (folded) | `/doctrinal-basis` | `/about/#doctrinal-basis` |
| Welcome! | `/home` | `/home` |
| About the Journal | `/journal/about` | `/journal/about` |
| Issues, Authors & Topics | `/journal/issues-authors-topics` | `/journal/issues-authors-topics` |
| Subscribe | `/journal/subscribe` | `/journal/subscribe` |
| Membership & Subscriptions (OLD) (folded) | `/membership-old` | `/membership/` |
| Membership & Subscriptions | `/membership` | `/membership` |
| Search (folded) | `/search-` | `/journal/` |
| Conference Speeches | `/speeches` | `/speeches` |
| Translations | `/translations` | `/translations` |

The three pages that are folded rather than routed, and why, are recorded
in `migrated-pages-triage.md`.
