# v2ray 全量规则集清单

更新 2027-01-02。路径为 dist 相对路径，Raw URL = `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/` + 路径。
`geoip-country` 来源 DB-IP Country Lite（CC BY 4.0）release 2027-01，更新 2027-01-02；IP 地理位置国家，与 rir-country 注册国家严格分开。IP Geolocation by DB-IP — https://db-ip.com。
`geoip-service` 来源 Loyalsoldier/geoip GEOIP 服务集（CC-BY-SA-4.0 / GPL-3.0）release 202612310016，更新 2027-01-02；google/netflix/telegram/twitter 服务前缀集，与 geoip-country/rir-country 严格分开，仅最新版、旧版 30 天内销毁。GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.
`china-list`/`google-cn`/`apple-cn` 来源 felixonmars/dnsmasq-china-list（WTFPL）@ 1353593db277f38fc4fad54ead95b9671183c342，更新 2027-01-02；独立类别，未并入 `cn`/`geolocation-cn`。其余 geosite 类别为 v2fly/domain-list-community（MIT）。

`geosite.dat` 含 1575 个 canonical 类别（值 230016），以 `geosite:<label>` 引用。

| 类别 |
|---|
| 0x0 |
| 115 |
| 1337x |
| 17zuoye |
| 18comic |
| 2ch |
| 2gis |
| 2kgames |
| 36kr |
| 4399 |
| 4chan |
| 4pda |
| 4plebs |
| 51job |
| 54647 |
| 58tongcheng |
| 5ch |
| 6park |
| 7tv |
| 800best |
| 8btc |
| 928plus |
| 9news |
| 9to5 |
| aamgame |
| abc |
| abema |
| accuweather |
| acer |
| acfun |
| actalis |
| activision |
| activision-blizzard |
| adblock |
| adblockplus |
| addthis |
| addtoany |
| adguard |
| adidas |
| adjust |
| adobe |
| adobe-activation |
| aerogard |
| afdian |
| afp |
| agilebits |
| agora |
| aiqicha |
| airbnb |
| airchina |
| airwick |
| aisiku |
| aixcoder |
| akamai |
| akiko |
| alibaba |
| alibabacloud |
| aligames |
| aliyun |
| aliyun-drive |
| aljazeera |
| alphabet |
| amap |
| amazon |
| amazontrust |
| amc |
| amd |
| amp |
| amplitude |
| anaconda |
| anandtech |
| android |
| anexia |
| anime |
| anker |
| annas-archive |
| anon-v |
| anthropic |
| ap |
| apa |
| aparat |
| apifox |
| apipost |
| apkcombo |
| apkmirror |
| apkpure |
| apple |
| apple-cn |
| apple-dev |
| apple-intelligence |
| apple-music |
| apple-pki |
| apple-podcasts |
| apple-tvplus |
| apple-update |
| appledaily |
| applysquare |
| aptoide |
| archive |
| archiveofourown |
| archivetoday |
| archlinux |
| arphic |
| artstation |
| asahi |
| askdiandian |
| asobo |
| asproex |
| asus |
| atlassian |
| att |
| attwatchtv |
| autodesk |
| autoru |
| auxgroup |
| avaxhome |
| aviasales |
| avito |
| avmoo |
| awempire |
| aws |
| aws-cn |
| azure |
| b3log |
| bahamut |
| baidu |
| baishancloud |
| baltamatica |
| bamtech |
| bandcamp |
| bandwagonhost |
| bangumi |
| barrons |
| bbc |
| bdsmhub |
| beats |
| beget |
| beisen |
| bestbuy |
| bestchange |
| bestore |
| bestv |
| betboom |
| bethesda |
| betterexplained |
| bilibili |
| bilibili-cdn |
| bilibili-game |
| bilibili2 |
| binance |
| bing |
| bitauto |
| bitflyer |
| bitly |
| bitrix |
| bitsquare |
| bitwarden |
| bjyouth |
| blender |
| blizzard |
| blogspot |
| bloomberg |
| bluearchive |
| bluepoch |
| bluepoch-games |
| bluesky |
| blurams |
| bmw |
| boboporn |
| boc |
| bohemia |
| bongacams |
| booking |
| books |
| boomerang |
| bootcdn |
| bootstrap |
| borneoschematics |
| boslife |
| boxun |
| boylove |
| braveux |
| brazzers |
| bridgestone |
| brightcove |
| brilliant |
| broadcom |
| btdig |
| bttzyw |
| bushiroad |
| buymeacoffee |
| buypass |
| bybit |
| bytedance |
| bytedance-ai-!cn |
| c-span |
| cabletv |
| cainiao |
| calgoncarbon |
| cambridge |
| camwhores |
| canon |
| canonical |
| canva |
| capitalonline |
| carrotquest |
| cas |
| casimages |
| catchplay |
| category-acg |
| category-ads |
| category-ads-all |
| category-ads-and-telemetry |
| category-ads-ir |
| category-ai-!cn |
| category-ai-chat-!cn |
| category-ai-cn |
| category-ai-ru |
| category-android-app-download |
| category-anticensorship |
| category-antivirus |
| category-automobile-cn |
| category-bank-cn |
| category-bank-ir |
| category-bank-jp |
| category-bank-mm |
| category-bank-ru |
| category-betting-ru |
| category-blog-cn |
| category-bourse-ir |
| category-browser-!cn |
| category-captcha |
| category-cas |
| category-cdn-!cn |
| category-cdn-cn |
| category-cn-expat |
| category-collaborate-cn |
| category-communication |
| category-companies |
| category-consent-management |
| category-container |
| category-cryptocurrency |
| category-ddns |
| category-dev |
| category-dev-cn |
| category-documents-cn |
| category-doh |
| category-ecommerce |
| category-ecommerce-ru |
| category-education-cn |
| category-education-ir |
| category-education-ru |
| category-electronic-cn |
| category-emby |
| category-enhance-gaming |
| category-enterprise-query-platform-cn |
| category-entertainment |
| category-entertainment-cn |
| category-entertainment-ru |
| category-finance |
| category-flight-simulator |
| category-food-cn |
| category-forums |
| category-forums-ir |
| category-forums-ru |
| category-game-accelerator-cn |
| category-game-platforms-download |
| category-games |
| category-games-!cn |
| category-games-cn |
| category-gov-ir |
| category-gov-ru |
| category-hospital-cn |
| category-httpdns-cn |
| category-insurance-ir |
| category-ip-geo-detect |
| category-ipfs |
| category-ir |
| category-logistics-cn |
| category-media |
| category-media-cn |
| category-media-ir |
| category-media-ru |
| category-media-ru-blocked |
| category-medicine-ru |
| category-mobile-repair |
| category-mooc-cn |
| category-netdisk-!cn |
| category-netdisk-cn |
| category-network-security-cn |
| category-news-ir |
| category-novel |
| category-ntp |
| category-ntp-cn |
| category-ntp-jp |
| category-number-verification-cn |
| category-olympiad-in-informatics |
| category-orgs |
| category-outsource-cn |
| category-password-management |
| category-payment-ir |
| category-porn |
| category-proxy-tunnels |
| category-pt |
| category-public-tracker |
| category-remote-control |
| category-retail-ru |
| category-ru |
| category-scholar-!cn |
| category-scholar-cn |
| category-scholar-hk |
| category-scholar-ir |
| category-scholar-uk |
| category-securities-cn |
| category-shopping-ir |
| category-social-media-!cn |
| category-social-media-cn |
| category-social-media-ir |
| category-speedtest |
| category-stun |
| category-tech-ir |
| category-tech-media |
| category-tech-media-ru |
| category-telemetry |
| category-tm |
| category-travel-ir |
| category-travel-ru |
| category-urlshortner |
| category-voip |
| category-vpnservices |
| category-web-archive |
| category-wiki-cn |
| cavporn |
| cbs |
| ccb |
| cctv |
| cdek |
| cdn77 |
| cdprojekt |
| ceno |
| cerebras |
| cern |
| certinomis |
| certum |
| changyou |
| chaoxing |
| chatango |
| chatwhores |
| cheetahmobile |
| chegg |
| chesscom |
| china-list |
| chinabroadnet |
| chinamobile |
| chinanews |
| chinapost |
| chinapower |
| chinaso |
| chinatelecom |
| chinatower |
| chinaunicom |
| chinaz |
| cian |
| cisco |
| citic |
| citizenlab |
| cityu-hk |
| ciweimao |
| ck101 |
| clarivate |
| clearasil |
| clearbit |
| clips4sale |
| cloudcone |
| cloudconvert |
| cloudflare |
| cloudflare-cn |
| cloudflare-ipfs |
| cloudinary |
| cloudns |
| clubhouse |
| cmb |
| cn |
| cnb |
| cnbc |
| cnbeta |
| cnblogs |
| cnet |
| cnki |
| cnn |
| code |
| codeberg |
| codecademy |
| codeforces |
| coding |
| coinone |
| collabora |
| colorfulclouds |
| comfy |
| comfy-ui-launcher |
| comodo |
| comssone |
| connectivity-check |
| contentful |
| coolapk |
| coomer |
| copymanga |
| corel |
| costco |
| coupang |
| coursera |
| cowlevel |
| cowtransfer |
| craigslist |
| creativecommons |
| csdn |
| csis |
| ctexcel |
| ctrip |
| ctyun |
| cuhk |
| cuinc |
| curseforge |
| cursor |
| cuttly |
| cybertrust |
| cygames |
| cylink |
| dailymail |
| dailymotion |
| dandanplay |
| dandanzan |
| dangdang |
| dart |
| dazn |
| dcard |
| ddmaicai |
| debian |
| decryptipastore |
| dedao |
| deepin |
| deepseek |
| deezer |
| dell |
| demonoid |
| deppon |
| deribit |
| dettol |
| deviantart |
| dewu |
| didi |
| digicert |
| digitalocean |
| digitalplayground |
| dingdatech |
| dingtalk |
| discord |
| discourse |
| discoveryplus |
| discuz |
| disney |
| disqus |
| divar |
| dji |
| dlercloud |
| dlsite |
| dmit |
| dmm |
| dmm-porn |
| dnspod |
| docker |
| doi |
| dola |
| dongchedi |
| dongjiao |
| douban |
| doubao |
| douyin |
| douyu |
| dowjones |
| dribbble |
| dropbox |
| drweb |
| dslreports |
| dsn-host |
| duckduckgo |
| duitang |
| duolingo |
| duowan |
| durex |
| duyaoss |
| dw |
| dwion |
| dyna |
| dynu |
| dzen |
| ea |
| eastmoney |
| easylist |
| ebay |
| ebuyer |
| economist |
| eduhk |
| edx |
| egghead |
| ehentai |
| electron |
| eleme |
| elevenlabs |
| elsevier |
| embark |
| embedly |
| embl |
| emojipedia |
| eneba |
| enfa |
| entermediadb |
| entrust |
| envato |
| envybox |
| epicbrowser |
| epicgames |
| epochmediagroup |
| erolabs |
| escapefromtarkov |
| eset |
| espn |
| espressif |
| esri |
| ethereum |
| everbright |
| evernote |
| f-droid |
| facebook |
| facebook-dev |
| faceit |
| falungong |
| familymart |
| fandom |
| fanfiction |
| fans66 |
| fansta |
| farfetch |
| faronics |
| fastlane |
| fastly |
| faststone |
| fcbox |
| fedora |
| feedly |
| feishu |
| fengxing |
| fflogs |
| fibank |
| ficbook |
| figma |
| filimo |
| finish |
| firebase |
| firefox |
| flatpak |
| flibusta |
| flickr |
| flowus |
| flowwow |
| flutter |
| fluxer |
| flyio |
| focuschina |
| fonbet |
| fontawesome |
| fontexplorer |
| fonts |
| fontshop |
| fontsinuse |
| forbes |
| formula1 |
| forza |
| fox |
| fqnovel |
| framer |
| freebuff |
| freecodecamp |
| freenode |
| ft |
| ftv |
| funpay |
| futu |
| fzdm |
| gaijin |
| gamersky |
| gamesplanet |
| gandi |
| ganji |
| gannett |
| garena |
| gateio |
| geetest |
| gemfury |
| genotek-ru |
| geolocation-!cn |
| geolocation-cn |
| gettyimages |
| getui |
| gfycat |
| ggsel |
| giffgaff |
| gigabyte |
| gimy |
| gismeteo |
| gitbook |
| gitee |
| github |
| github-copilot |
| github1s |
| gitlab |
| gitv |
| globalsign |
| globalvoices |
| globo |
| glyphs |
| gmo-internet |
| godaddy |
| gofundme |
| gog |
| golang |
| goodreads |
| google |
| google-cn |
| google-deepmind |
| google-gemini |
| google-play |
| google-registry |
| google-registry-tld |
| google-scholar |
| google-trust-services |
| googlefcm |
| goproxy |
| goqsystem |
| gracg |
| grafanalabs |
| grapheneos |
| gravatar |
| greatfire |
| gree |
| groq |
| group-ib |
| growingio |
| gucci |
| guo |
| guokr |
| habr |
| haier |
| hainanairlines |
| haitang |
| hamivideo |
| hanyi |
| harpercollins |
| hashicorp |
| haskell |
| haveibeenpwned |
| hbo |
| hcaptcha |
| hdrezka |
| headhunter |
| hentaichen |
| hentaivn |
| herogame |
| heroku |
| hetzner |
| heyzo |
| hikvision |
| hinet |
| hinet-eca |
| hisense |
| hitun |
| hkbn |
| hkbu |
| hkedcity |
| hketgroup |
| hkgolden |
| hkt |
| hku |
| hkust |
| hm |
| homebrew |
| homedepot |
| hongkongpost |
| honor |
| hooligapps |
| hotstar |
| hoyoverse |
| hp |
| hpe |
| hsbc |
| hsbc-cn |
| huanghuagang |
| huawei |
| huawei-dev |
| huaweicloud |
| hubblephone |
| huffpost |
| hugecore |
| huggingface |
| hujiang |
| hulu |
| humblebundle |
| hunantv |
| huobi |
| hupu |
| hupun |
| hurricaneelectric |
| huya |
| hypergryph |
| ibkr |
| ibm |
| icable |
| icbc |
| icloud |
| icloudprivaterelay |
| ideco-ru |
| identrust |
| idg |
| ieee |
| ifanr |
| ifast |
| iflytek |
| ihuman |
| iina |
| ikea |
| illgames |
| illusion |
| illusion-nonofficial |
| imagebam |
| imagecurl |
| imageshack |
| imagetwist |
| imdb |
| imgbb |
| imgix |
| imgur |
| imperialcollege |
| infowars |
| infrapedia |
| inoreader |
| inshot |
| insider |
| instagram |
| intel |
| intel-dev |
| intercom |
| internet-archive |
| intsig |
| intuit |
| ipip |
| iqiyi |
| isgd |
| ishumei |
| itchio |
| itiger |
| itunes |
| ixbt |
| ixsystems |
| iyf |
| jable |
| japonx |
| java |
| javbus |
| javcc |
| javdb |
| javwide |
| jd |
| jetbrains |
| jetbrains-ai |
| jfrog |
| jianshu |
| jibencaozuo |
| jiemian |
| jiguang |
| jinshuju |
| jiyukobo |
| jkf |
| jlc |
| johren |
| jquery |
| jsdelivr |
| jtexpress |
| juejin |
| jushuitan |
| justav |
| justmysocks |
| jutongbao |
| jwplayer |
| kaggle |
| kakao |
| kanzhongguo |
| kaspersky |
| kechuang |
| keep |
| kemono |
| kernel |
| keybase |
| khanacademy |
| kick |
| kindle |
| kindle4rss |
| kingdee |
| kingkonglive |
| kingsoft |
| kinopoisk |
| kinopub |
| kkbox |
| kktv |
| kodi |
| kodik |
| konachan |
| konami |
| kontur |
| koolearn |
| kraken |
| ku6 |
| kuaidi100 |
| kuaikan |
| kuaishou |
| kuaiyikeji |
| kubakuba |
| kubernetes |
| kucoin |
| kugou |
| kurogames |
| kuwo |
| kyodonews |
| lagou |
| landian |
| lantern |
| lanzou |
| laracasts |
| lark |
| lark-global |
| lastfm |
| lastpass |
| launchpad |
| lavteam |
| le |
| lenovo |
| lethalhardcore |
| letsencrypt |
| lg |
| lianjia |
| liberapay |
| libgen |
| librewolf |
| liepin |
| lifewire |
| ligastavok |
| lighter |
| lihkg |
| likee |
| limelight |
| linakesi |
| line |
| linguee |
| linkedin |
| linotype |
| linux |
| linuxdo |
| lisiku |
| litv |
| livejournal |
| liveperson |
| lizhi |
| lkcoffee |
| localbitcoins |
| localizejs |
| logitech |
| londonreal |
| longbridge |
| louisvuitton |
| lowiro |
| ltn |
| lumion |
| lysol |
| madshi |
| mafengwo |
| magnit |
| mailcom |
| mailru |
| mailru-group |
| mainichi |
| manhuagui |
| manhuaren |
| manorama |
| manoto |
| manus |
| maocloud |
| mapbox |
| marvel |
| mastercard |
| masterclass |
| matrix |
| matters |
| mcdonalds |
| mdn |
| meadjohnson |
| mediachinesegroup |
| mediascope-ru |
| medium |
| meduza |
| mega |
| megafon |
| meipian |
| meitu |
| meituan |
| meizu |
| messenger |
| meta |
| meta-ai |
| metabrainz |
| metacritic |
| metart |
| miaomiaozhe |
| microsoft |
| microsoft-dev |
| microsoft-pki |
| midea |
| mihoyo |
| mihoyo-cn |
| mikrotik |
| mindbox |
| mindgeek |
| mindgeek-porn |
| mini |
| miniso |
| miraheze |
| missav |
| misskey |
| misskey-universe |
| mit |
| mixi |
| mobile01 |
| mocha |
| modrinth |
| mogujie |
| mojang |
| moji |
| momo |
| mongodb |
| monotype |
| moonvy |
| morisawa |
| mortein |
| mosmetro |
| motorola |
| movefree |
| moxing |
| mozilla |
| mrbeast |
| msi |
| msn |
| mts-ru |
| mubi |
| mucinex |
| mudvod |
| muji |
| musixmatch |
| mvideo |
| mxroute |
| mydirtyhobby |
| myfonts |
| myoffice-ru |
| myradio |
| mytvsuper |
| mzed |
| n26 |
| n3ro |
| narwal |
| nationalgeographic |
| naver |
| nbcuniversal |
| neowin |
| netcraze |
| netcup |
| netease |
| netflav |
| netflix |
| netlify |
| neuralink |
| newegg |
| newgrounds |
| newscorp |
| newsmax |
| nexitally |
| nexo |
| nexon |
| nexusmods |
| nfnews |
| nga |
| nginx |
| ngrok |
| nhk |
| nic-ru |
| nicegram |
| niconico |
| nike |
| nikkan-gendai |
| nikke |
| nikkei |
| nintendo |
| nist |
| nixos |
| nodejs |
| nodeseek |
| noip |
| nordstrom |
| nordvpn |
| notion |
| now |
| nowcoder |
| npmjs |
| nudevista |
| nurofen |
| nutaku |
| nvidia |
| nyaa |
| nypost |
| nytimes |
| oan |
| oculus |
| ogury |
| ok |
| okaapps |
| okjike |
| okko |
| okx |
| olevod |
| onedrive |
| onekey |
| oneplus |
| ookla-speedtest |
| op |
| openai |
| opencollective |
| openjsfoundation |
| openrec |
| opensourceinsights |
| openspeedtest |
| openstreetmap |
| openweather |
| openwrt |
| openx |
| oppo |
| oracle |
| oreilly |
| organicmaps |
| origin |
| oschina |
| oskelly |
| osu |
| otpbank |
| oup |
| overclockers-ru |
| ozon |
| pagecdn |
| panasonic |
| pandanet |
| paofuyun |
| paskoocheh |
| pastebin |
| patreon |
| pawchive |
| paypal |
| pbs |
| pccw |
| pchome |
| pearson |
| peppy |
| perl |
| perplexity |
| petrochina |
| pgyer |
| phoenix |
| picacg |
| picsee |
| pikpak |
| pinduoduo |
| pingan |
| pingcap |
| pinggy |
| pingpe |
| pingsx |
| pinkcore |
| pinterest |
| piratebay |
| pixhost |
| pixiv |
| pixnet |
| playboy |
| playcover |
| playstation |
| plex |
| plutotv |
| pocketcasts |
| poe |
| polocloud |
| polymer |
| polyu |
| polyv |
| pornhub |
| pornpros |
| positive-technologies |
| postimages |
| pptv |
| primevideo |
| private |
| progress |
| projectmoon |
| projectpoi |
| projectsekai |
| proquest |
| protonmail |
| pstorage |
| ptt |
| pubg |
| pubmatic |
| pugpig |
| purikonejp |
| python |
| qcc |
| qcloud |
| qianxin |
| qihoo360 |
| qimao |
| qingcloud |
| qingtingfm |
| qiniu |
| qixin |
| qnap |
| qt |
| qualcomm |
| quantil |
| quip |
| quora |
| qwant |
| qweather |
| radiko |
| raiffeisenbank |
| rakuten |
| rarbg |
| razer |
| rb |
| reabble |
| readthedocs |
| reagroup |
| realclear |
| realitykings |
| realtype |
| rebrandly |
| reddit |
| redhat |
| redis |
| redotpay |
| redtube |
| regru |
| remnawave |
| renren |
| reurl |
| reuters |
| rferl |
| riot |
| roblox |
| roborock |
| rockstar |
| roku |
| rossiyasegodnya |
| rostelecom |
| rsshub |
| rsshub-3rd |
| rt |
| rthk |
| ruanmei |
| ruby |
| rubychina |
| ruleoflaw |
| rumble |
| rust |
| ruten |
| rutracker |
| rutube |
| safepal |
| sakurafrp |
| salesforce |
| samsung |
| sankei |
| sb |
| sber |
| sberbank |
| scala |
| scaleflex |
| scenesource |
| schoopia |
| schwab |
| sci |
| sci-hub |
| sciencedirect |
| scmp |
| scp |
| seasun |
| secom |
| sectigo |
| segment |
| segmentfault |
| sehuatang |
| selectel |
| sentry |
| servicepipe |
| setapp |
| setn |
| sf-express |
| shadowsockscom |
| shanbay |
| sharethis |
| shireyishunjian |
| shopee |
| shopify |
| shorturl |
| showtimeanytime |
| shuqi |
| signal |
| sina |
| singtaonewscorp |
| sinopec |
| sitepoint |
| skillshare |
| sky |
| skyeng |
| skyperfect |
| skyworth |
| slack |
| slideshare |
| sling |
| smartone |
| smena |
| smtiaojiaoshi |
| smzdm |
| snap |
| snapcraft |
| snapp |
| snk |
| snodehome |
| softbank |
| softether |
| sogou |
| sohu |
| sokolov |
| sonemic |
| sony |
| sonypictures |
| soundcloud |
| soundofhope |
| sourceforge |
| sourcehut |
| soyjakparty |
| spacemail |
| spaceship |
| spacex |
| spankbang |
| speedtest |
| spiceworks |
| spotify |
| springer |
| squareup |
| squirrelvpn |
| sslcom |
| ssrcloud |
| st |
| stackexchange |
| stackpath |
| stage1st |
| standardchartered |
| starbucks |
| starfieldtech |
| starplus |
| startpage |
| starworld |
| staticfile |
| steam |
| steaminventoryhelper |
| steamunlocked |
| steemit |
| sto-express |
| straitsx |
| streamable |
| strepsils |
| strikingly |
| stripe |
| subscene |
| suishouji |
| sumkoo |
| suning |
| suno |
| supercell |
| supersonic |
| surflite |
| suruga-ya |
| svp |
| swag |
| swift |
| swisssign |
| sxl |
| symantec |
| symantec-pki |
| synology |
| t2-ru |
| taboola |
| taihe |
| taikang |
| tailscale |
| take-two |
| talkatone |
| taomee |
| taptap |
| target |
| taylorfrancis |
| tbank-ru |
| tcl |
| teambition |
| teamspeak |
| teamviewer |
| technogym |
| techpowerup |
| techtimes |
| ted |
| telegram |
| telekom |
| temp-mail |
| tencent |
| tencent-dev |
| tencent-games |
| tencent-tme |
| tendcloud |
| terabox |
| termux |
| tesla |
| test |
| test-ipv6 |
| tex |
| tgbus |
| theboringcompany |
| theguardian |
| theinitium |
| thelinuxfoundation |
| theporndude |
| thescoregroup |
| thesun |
| thetimes |
| thetype |
| thomsonreuters |
| threads |
| tiancity |
| tianyancha |
| tidal |
| tidelift |
| tiktok |
| tilda |
| timeweb |
| tinyurl |
| tld-!cn |
| tld-cn |
| tld-opennic |
| tld-ru |
| tmdb |
| tmtpost |
| tokyo-sports |
| tokyo-toshokan |
| tonec |
| tongcheng |
| tongfang |
| tor |
| torproject |
| trackernetwork |
| trae |
| translatewiki |
| transtelecom |
| trello |
| trustasia |
| trustwallet |
| trustwave |
| truyen-hentai |
| tsquare |
| tube8 |
| tubi |
| tumblr |
| tutanota |
| tvb |
| tvdb |
| tver |
| twca |
| twilio |
| twitch |
| twitter |
| typekit |
| typenetwork |
| typography |
| uber |
| ubiquiti |
| ubisoft |
| ubuntu |
| ubuntukylin |
| uc |
| ucloud |
| ucoz |
| udacity |
| udemy |
| udn |
| umeng |
| unext |
| unionpay |
| unity |
| unitychina |
| uoliv |
| upai |
| usersdrive |
| uu-chat |
| v2ex |
| v2ray |
| v8 |
| vancl |
| vanish |
| vaptcha |
| vatsim |
| veet |
| vercel |
| verisign |
| verisign-pki |
| verizon |
| vgtime |
| viber |
| vilavpn |
| vimeo |
| visa |
| visualarts |
| viu |
| vivo |
| vixengroup |
| vk |
| vmware |
| voanews |
| vodafone |
| vokino |
| volcengine |
| volmoe |
| volvo |
| voxmedia |
| vpngate |
| vrcdn |
| vrchat |
| vrzwk |
| vultr |
| w3schools |
| wallhaven |
| walmart |
| wanfang |
| wangsu |
| wanmei |
| wantmedia |
| wargaming |
| wasu |
| watchout |
| wbgames |
| weathercn |
| webex |
| webflow |
| webnovel |
| webtype |
| weiphone |
| wenshushu |
| westerndigital |
| whatsapp |
| wholefoodsmarket |
| whoosh |
| wikidot |
| wikihow |
| wikimedia |
| wildberries |
| windsurf |
| windy |
| wink |
| winline |
| wise |
| wisekey |
| wish |
| wistia |
| wiwide |
| wix |
| wjx |
| wolai |
| woolite |
| wordpress |
| wps |
| wsj |
| wwe |
| wynd |
| x |
| x5 |
| xai |
| xbox |
| xd |
| xda |
| xdty |
| xedge |
| xhamster |
| xiaoheihe |
| xiaohongshu |
| xiaomi |
| xiaomi-ai |
| xiaomi-iot |
| xiaoyuzhou |
| ximalaya |
| xingkongwuxianmedia |
| xingrz |
| xinhua |
| xnxx |
| xtom |
| xueersi |
| xueqiu |
| xunlei |
| xvideos |
| yadro |
| yahoo |
| yandex |
| ycombinator |
| ymtc |
| ynet |
| ynoproject |
| yokaverse |
| yomiuri |
| yostar |
| youjizz |
| youku |
| youmind |
| youporn |
| youquan |
| youtube |
| youzan |
| yto-express |
| yuanbei |
| yuanfudao |
| yuewen |
| yuketang |
| yundaex |
| yunfanjiasu |
| yunlaopo |
| yy |
| z-library |
| z3x-team |
| zaobao |
| zb |
| zdns |
| zee |
| zeetv |
| zendesk |
| zeplin |
| zhangtao |
| zhihu |
| zhimeishe |
| zhubajie |
| ziroom |
| zoho |
| zoom |
| zotero |
| zscaler |
| zte |
| zto-express |
| zuoyebang |
| zynga |

## geoip-country（DB-IP 地理位置国家，CC BY 4.0）

| label | 规则数 | 文件 |
|---|---:|---|
| ad | 297 | `v2ray/geoip-country/ad.json` |
| ae | 3332 | `v2ray/geoip-country/ae.json` |
| af | 476 | `v2ray/geoip-country/af.json` |
| ag | 179 | `v2ray/geoip-country/ag.json` |
| ai | 122 | `v2ray/geoip-country/ai.json` |
| al | 1510 | `v2ray/geoip-country/al.json` |
| am | 651 | `v2ray/geoip-country/am.json` |
| ao | 434 | `v2ray/geoip-country/ao.json` |
| aq | 373 | `v2ray/geoip-country/aq.json` |
| ar | 5733 | `v2ray/geoip-country/ar.json` |
| as | 201 | `v2ray/geoip-country/as.json` |
| at | 6496 | `v2ray/geoip-country/at.json` |
| au | 115870 | `v2ray/geoip-country/au.json` |
| aw | 104 | `v2ray/geoip-country/aw.json` |
| ax | 99 | `v2ray/geoip-country/ax.json` |
| az | 741 | `v2ray/geoip-country/az.json` |
| ba | 497 | `v2ray/geoip-country/ba.json` |
| bb | 246 | `v2ray/geoip-country/bb.json` |
| bd | 4657 | `v2ray/geoip-country/bd.json` |
| be | 30226 | `v2ray/geoip-country/be.json` |
| bf | 212 | `v2ray/geoip-country/bf.json` |
| bg | 3200 | `v2ray/geoip-country/bg.json` |
| bh | 438 | `v2ray/geoip-country/bh.json` |
| bi | 104 | `v2ray/geoip-country/bi.json` |
| bj | 161 | `v2ray/geoip-country/bj.json` |
| bl | 66 | `v2ray/geoip-country/bl.json` |
| bm | 249 | `v2ray/geoip-country/bm.json` |
| bn | 188 | `v2ray/geoip-country/bn.json` |
| bo | 427 | `v2ray/geoip-country/bo.json` |
| bq | 55 | `v2ray/geoip-country/bq.json` |
| br | 23208 | `v2ray/geoip-country/br.json` |
| bs | 217 | `v2ray/geoip-country/bs.json` |
| bt | 214 | `v2ray/geoip-country/bt.json` |
| bv | 16 | `v2ray/geoip-country/bv.json` |
| bw | 213 | `v2ray/geoip-country/bw.json` |
| by | 608 | `v2ray/geoip-country/by.json` |
| bz | 278 | `v2ray/geoip-country/bz.json` |
| ca | 63439 | `v2ray/geoip-country/ca.json` |
| cc | 42 | `v2ray/geoip-country/cc.json` |
| cd | 302 | `v2ray/geoip-country/cd.json` |
| cf | 92 | `v2ray/geoip-country/cf.json` |
| cg | 156 | `v2ray/geoip-country/cg.json` |
| ch | 57020 | `v2ray/geoip-country/ch.json` |
| ci | 430 | `v2ray/geoip-country/ci.json` |
| ck | 76 | `v2ray/geoip-country/ck.json` |
| cl | 3180 | `v2ray/geoip-country/cl.json` |
| cm | 259 | `v2ray/geoip-country/cm.json` |
| cn | 15353 | `v2ray/geoip-country/cn.json` |
| co | 5050 | `v2ray/geoip-country/co.json` |
| cr | 846 | `v2ray/geoip-country/cr.json` |
| cu | 243 | `v2ray/geoip-country/cu.json` |
| cv | 167 | `v2ray/geoip-country/cv.json` |
| cw | 232 | `v2ray/geoip-country/cw.json` |
| cx | 46 | `v2ray/geoip-country/cx.json` |
| cy | 1363 | `v2ray/geoip-country/cy.json` |
| cz | 8811 | `v2ray/geoip-country/cz.json` |
| de | 56669 | `v2ray/geoip-country/de.json` |
| dj | 241 | `v2ray/geoip-country/dj.json` |
| dk | 4389 | `v2ray/geoip-country/dk.json` |
| dm | 108 | `v2ray/geoip-country/dm.json` |
| do | 1296 | `v2ray/geoip-country/do.json` |
| dz | 312 | `v2ray/geoip-country/dz.json` |
| ec | 1434 | `v2ray/geoip-country/ec.json` |
| ee | 2455 | `v2ray/geoip-country/ee.json` |
| eg | 757 | `v2ray/geoip-country/eg.json` |
| eh | 27 | `v2ray/geoip-country/eh.json` |
| er | 79 | `v2ray/geoip-country/er.json` |
| es | 17979 | `v2ray/geoip-country/es.json` |
| et | 148 | `v2ray/geoip-country/et.json` |
| fi | 5512 | `v2ray/geoip-country/fi.json` |
| fj | 162 | `v2ray/geoip-country/fj.json` |
| fk | 93 | `v2ray/geoip-country/fk.json` |
| fm | 96 | `v2ray/geoip-country/fm.json` |
| fo | 116 | `v2ray/geoip-country/fo.json` |
| fr | 33553 | `v2ray/geoip-country/fr.json` |
| ga | 174 | `v2ray/geoip-country/ga.json` |
| gb | 63862 | `v2ray/geoip-country/gb.json` |
| gd | 153 | `v2ray/geoip-country/gd.json` |
| ge | 694 | `v2ray/geoip-country/ge.json` |
| gf | 134 | `v2ray/geoip-country/gf.json` |
| gg | 195 | `v2ray/geoip-country/gg.json` |
| gh | 474 | `v2ray/geoip-country/gh.json` |
| gi | 178 | `v2ray/geoip-country/gi.json` |
| gl | 168 | `v2ray/geoip-country/gl.json` |
| gm | 128 | `v2ray/geoip-country/gm.json` |
| gn | 160 | `v2ray/geoip-country/gn.json` |
| gp | 178 | `v2ray/geoip-country/gp.json` |
| gq | 104 | `v2ray/geoip-country/gq.json` |
| gr | 1788 | `v2ray/geoip-country/gr.json` |
| gs | 50 | `v2ray/geoip-country/gs.json` |
| gt | 773 | `v2ray/geoip-country/gt.json` |
| gu | 341 | `v2ray/geoip-country/gu.json` |
| gw | 89 | `v2ray/geoip-country/gw.json` |
| gy | 123 | `v2ray/geoip-country/gy.json` |
| hk | 18824 | `v2ray/geoip-country/hk.json` |
| hm | 26 | `v2ray/geoip-country/hm.json` |
| hn | 772 | `v2ray/geoip-country/hn.json` |
| hr | 850 | `v2ray/geoip-country/hr.json` |
| ht | 155 | `v2ray/geoip-country/ht.json` |
| hu | 2150 | `v2ray/geoip-country/hu.json` |
| id | 11208 | `v2ray/geoip-country/id.json` |
| ie | 9511 | `v2ray/geoip-country/ie.json` |
| il | 3458 | `v2ray/geoip-country/il.json` |
| im | 417 | `v2ray/geoip-country/im.json` |
| in | 19599 | `v2ray/geoip-country/in.json` |
| io | 56 | `v2ray/geoip-country/io.json` |
| iq | 1041 | `v2ray/geoip-country/iq.json` |
| ir | 3120 | `v2ray/geoip-country/ir.json` |
| is | 704 | `v2ray/geoip-country/is.json` |
| it | 12182 | `v2ray/geoip-country/it.json` |
| je | 353 | `v2ray/geoip-country/je.json` |
| jm | 335 | `v2ray/geoip-country/jm.json` |
| jo | 452 | `v2ray/geoip-country/jo.json` |
| jp | 31168 | `v2ray/geoip-country/jp.json` |
| ke | 1452 | `v2ray/geoip-country/ke.json` |
| kg | 383 | `v2ray/geoip-country/kg.json` |
| kh | 727 | `v2ray/geoip-country/kh.json` |
| ki | 115 | `v2ray/geoip-country/ki.json` |
| km | 97 | `v2ray/geoip-country/km.json` |
| kn | 150 | `v2ray/geoip-country/kn.json` |
| kp | 481 | `v2ray/geoip-country/kp.json` |
| kr | 7174 | `v2ray/geoip-country/kr.json` |
| kw | 458 | `v2ray/geoip-country/kw.json` |
| ky | 170 | `v2ray/geoip-country/ky.json` |
| kz | 1997 | `v2ray/geoip-country/kz.json` |
| la | 380 | `v2ray/geoip-country/la.json` |
| lb | 655 | `v2ray/geoip-country/lb.json` |
| lc | 147 | `v2ray/geoip-country/lc.json` |
| li | 364 | `v2ray/geoip-country/li.json` |
| lk | 1980 | `v2ray/geoip-country/lk.json` |
| lr | 171 | `v2ray/geoip-country/lr.json` |
| ls | 119 | `v2ray/geoip-country/ls.json` |
| lt | 1818 | `v2ray/geoip-country/lt.json` |
| lu | 1866 | `v2ray/geoip-country/lu.json` |
| lv | 1735 | `v2ray/geoip-country/lv.json` |
| ly | 206 | `v2ray/geoip-country/ly.json` |
| ma | 499 | `v2ray/geoip-country/ma.json` |
| mc | 216 | `v2ray/geoip-country/mc.json` |
| md | 1253 | `v2ray/geoip-country/md.json` |
| me | 265 | `v2ray/geoip-country/me.json` |
| mf | 90 | `v2ray/geoip-country/mf.json` |
| mg | 157 | `v2ray/geoip-country/mg.json` |
| mh | 79 | `v2ray/geoip-country/mh.json` |
| mk | 374 | `v2ray/geoip-country/mk.json` |
| ml | 146 | `v2ray/geoip-country/ml.json` |
| mm | 650 | `v2ray/geoip-country/mm.json` |
| mn | 468 | `v2ray/geoip-country/mn.json` |
| mo | 564 | `v2ray/geoip-country/mo.json` |
| mp | 65 | `v2ray/geoip-country/mp.json` |
| mq | 171 | `v2ray/geoip-country/mq.json` |
| mr | 127 | `v2ray/geoip-country/mr.json` |
| ms | 109 | `v2ray/geoip-country/ms.json` |
| mt | 509 | `v2ray/geoip-country/mt.json` |
| mu | 11082 | `v2ray/geoip-country/mu.json` |
| mv | 166 | `v2ray/geoip-country/mv.json` |
| mw | 212 | `v2ray/geoip-country/mw.json` |
| mx | 5785 | `v2ray/geoip-country/mx.json` |
| my | 3452 | `v2ray/geoip-country/my.json` |
| mz | 242 | `v2ray/geoip-country/mz.json` |
| na | 361 | `v2ray/geoip-country/na.json` |
| nc | 147 | `v2ray/geoip-country/nc.json` |
| ne | 186 | `v2ray/geoip-country/ne.json` |
| nf | 53 | `v2ray/geoip-country/nf.json` |
| ng | 1387 | `v2ray/geoip-country/ng.json` |
| ni | 231 | `v2ray/geoip-country/ni.json` |
| nl | 123198 | `v2ray/geoip-country/nl.json` |
| no | 4711 | `v2ray/geoip-country/no.json` |
| np | 693 | `v2ray/geoip-country/np.json` |
| nr | 77 | `v2ray/geoip-country/nr.json` |
| nu | 65 | `v2ray/geoip-country/nu.json` |
| nz | 3858 | `v2ray/geoip-country/nz.json` |
| om | 433 | `v2ray/geoip-country/om.json` |
| pa | 1011 | `v2ray/geoip-country/pa.json` |
| pe | 1977 | `v2ray/geoip-country/pe.json` |
| pf | 197 | `v2ray/geoip-country/pf.json` |
| pg | 294 | `v2ray/geoip-country/pg.json` |
| ph | 3236 | `v2ray/geoip-country/ph.json` |
| pk | 1831 | `v2ray/geoip-country/pk.json` |
| pl | 15657 | `v2ray/geoip-country/pl.json` |
| pm | 68 | `v2ray/geoip-country/pm.json` |
| pn | 32 | `v2ray/geoip-country/pn.json` |
| pr | 1727 | `v2ray/geoip-country/pr.json` |
| ps | 695 | `v2ray/geoip-country/ps.json` |
| pt | 2639 | `v2ray/geoip-country/pt.json` |
| pw | 82 | `v2ray/geoip-country/pw.json` |
| py | 541 | `v2ray/geoip-country/py.json` |
| qa | 468 | `v2ray/geoip-country/qa.json` |
| re | 348 | `v2ray/geoip-country/re.json` |
| ro | 4910 | `v2ray/geoip-country/ro.json` |
| rs | 1913 | `v2ray/geoip-country/rs.json` |
| ru | 23326 | `v2ray/geoip-country/ru.json` |
| rw | 206 | `v2ray/geoip-country/rw.json` |
| sa | 2242 | `v2ray/geoip-country/sa.json` |
| sb | 247 | `v2ray/geoip-country/sb.json` |
| sc | 892 | `v2ray/geoip-country/sc.json` |
| sd | 163 | `v2ray/geoip-country/sd.json` |
| se | 13208 | `v2ray/geoip-country/se.json` |
| sg | 63600 | `v2ray/geoip-country/sg.json` |
| sh | 65 | `v2ray/geoip-country/sh.json` |
| si | 1309 | `v2ray/geoip-country/si.json` |
| sj | 43 | `v2ray/geoip-country/sj.json` |
| sk | 1487 | `v2ray/geoip-country/sk.json` |
| sl | 177 | `v2ray/geoip-country/sl.json` |
| sm | 129 | `v2ray/geoip-country/sm.json` |
| sn | 183 | `v2ray/geoip-country/sn.json` |
| so | 177 | `v2ray/geoip-country/so.json` |
| sr | 141 | `v2ray/geoip-country/sr.json` |
| ss | 152 | `v2ray/geoip-country/ss.json` |
| st | 89 | `v2ray/geoip-country/st.json` |
| sv | 446 | `v2ray/geoip-country/sv.json` |
| sx | 75 | `v2ray/geoip-country/sx.json` |
| sy | 413 | `v2ray/geoip-country/sy.json` |
| sz | 136 | `v2ray/geoip-country/sz.json` |
| tc | 79 | `v2ray/geoip-country/tc.json` |
| td | 116 | `v2ray/geoip-country/td.json` |
| tf | 31 | `v2ray/geoip-country/tf.json` |
| tg | 125 | `v2ray/geoip-country/tg.json` |
| th | 3115 | `v2ray/geoip-country/th.json` |
| tj | 273 | `v2ray/geoip-country/tj.json` |
| tk | 66 | `v2ray/geoip-country/tk.json` |
| tl | 134 | `v2ray/geoip-country/tl.json` |
| tm | 107 | `v2ray/geoip-country/tm.json` |
| tn | 201 | `v2ray/geoip-country/tn.json` |
| to | 95 | `v2ray/geoip-country/to.json` |
| tr | 7712 | `v2ray/geoip-country/tr.json` |
| tt | 236 | `v2ray/geoip-country/tt.json` |
| tv | 106 | `v2ray/geoip-country/tv.json` |
| tw | 11104 | `v2ray/geoip-country/tw.json` |
| tz | 613 | `v2ray/geoip-country/tz.json` |
| ua | 6491 | `v2ray/geoip-country/ua.json` |
| ug | 415 | `v2ray/geoip-country/ug.json` |
| um | 35 | `v2ray/geoip-country/um.json` |
| us | 268012 | `v2ray/geoip-country/us.json` |
| uy | 312 | `v2ray/geoip-country/uy.json` |
| uz | 658 | `v2ray/geoip-country/uz.json` |
| va | 163 | `v2ray/geoip-country/va.json` |
| vc | 127 | `v2ray/geoip-country/vc.json` |
| ve | 1366 | `v2ray/geoip-country/ve.json` |
| vg | 385 | `v2ray/geoip-country/vg.json` |
| vi | 211 | `v2ray/geoip-country/vi.json` |
| vn | 3312 | `v2ray/geoip-country/vn.json` |
| vu | 145 | `v2ray/geoip-country/vu.json` |
| wf | 72 | `v2ray/geoip-country/wf.json` |
| ws | 99 | `v2ray/geoip-country/ws.json` |
| xk | 294 | `v2ray/geoip-country/xk.json` |
| ye | 143 | `v2ray/geoip-country/ye.json` |
| yt | 85 | `v2ray/geoip-country/yt.json` |
| za | 9481 | `v2ray/geoip-country/za.json` |
| zm | 254 | `v2ray/geoip-country/zm.json` |
| zw | 356 | `v2ray/geoip-country/zw.json` |
| zz | 18 | `v2ray/geoip-country/zz.json` |

## geoip-service（Loyalsoldier GEOIP 服务集，CC-BY-SA-4.0/GPL-3.0）

| label | 规则数 | 文件 |
|---|---:|---|
| google | 6733 | `v2ray/geoip-service/google.json` |
| netflix | 122 | `v2ray/geoip-service/netflix.json` |
| telegram | 12 | `v2ray/geoip-service/telegram.json` |
| twitter | 20 | `v2ray/geoip-service/twitter.json` |
