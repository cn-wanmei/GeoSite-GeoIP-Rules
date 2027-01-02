# xray 全量规则集清单

更新 2027-01-02。路径为 dist 相对路径，Raw URL = `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/` + 路径。
`geoip-country` 来源 DB-IP Country Lite（CC BY 4.0）release 2027-01，更新 2027-01-02；IP 地理位置国家，与 rir-country 注册国家严格分开。IP Geolocation by DB-IP — https://db-ip.com。
`geoip-service` 来源 Loyalsoldier/geoip GEOIP 服务集（CC-BY-SA-4.0 / GPL-3.0）release 202612310016，更新 2027-01-02；cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter 服务前缀集，与 geoip-country/rir-country 严格分开，仅最新版、旧版 30 天内销毁。GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.
`china-list`/`google-cn`/`apple-cn` 来源 felixonmars/dnsmasq-china-list（WTFPL）@ 1353593db277f38fc4fad54ead95b9671183c342，更新 2027-01-02；独立类别，未并入 `cn`/`geolocation-cn`。其余 geosite 类别为 v2fly/domain-list-community（MIT）。

`geosite.dat` 含 1575 个 canonical 类别（值 230016），以 `geosite:<label>` 引用；`geoip.dat` 含 DB-IP geoip-country 全部 251 个国家类别（值 1318583，CC BY 4.0），以 `geoip:<cc>` / `ext:geoip.dat:<cc>` 引用，无 private/服务集类别。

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
| ad | 297 | `xray/geoip-country/ad.json`<br>`xray/geoip.dat` |
| ae | 3332 | `xray/geoip-country/ae.json`<br>`xray/geoip.dat` |
| af | 476 | `xray/geoip-country/af.json`<br>`xray/geoip.dat` |
| ag | 179 | `xray/geoip-country/ag.json`<br>`xray/geoip.dat` |
| ai | 122 | `xray/geoip-country/ai.json`<br>`xray/geoip.dat` |
| al | 1510 | `xray/geoip-country/al.json`<br>`xray/geoip.dat` |
| am | 651 | `xray/geoip-country/am.json`<br>`xray/geoip.dat` |
| ao | 434 | `xray/geoip-country/ao.json`<br>`xray/geoip.dat` |
| aq | 373 | `xray/geoip-country/aq.json`<br>`xray/geoip.dat` |
| ar | 5733 | `xray/geoip-country/ar.json`<br>`xray/geoip.dat` |
| as | 201 | `xray/geoip-country/as.json`<br>`xray/geoip.dat` |
| at | 6496 | `xray/geoip-country/at.json`<br>`xray/geoip.dat` |
| au | 115870 | `xray/geoip-country/au.json`<br>`xray/geoip.dat` |
| aw | 104 | `xray/geoip-country/aw.json`<br>`xray/geoip.dat` |
| ax | 99 | `xray/geoip-country/ax.json`<br>`xray/geoip.dat` |
| az | 741 | `xray/geoip-country/az.json`<br>`xray/geoip.dat` |
| ba | 497 | `xray/geoip-country/ba.json`<br>`xray/geoip.dat` |
| bb | 246 | `xray/geoip-country/bb.json`<br>`xray/geoip.dat` |
| bd | 4657 | `xray/geoip-country/bd.json`<br>`xray/geoip.dat` |
| be | 30226 | `xray/geoip-country/be.json`<br>`xray/geoip.dat` |
| bf | 212 | `xray/geoip-country/bf.json`<br>`xray/geoip.dat` |
| bg | 3200 | `xray/geoip-country/bg.json`<br>`xray/geoip.dat` |
| bh | 438 | `xray/geoip-country/bh.json`<br>`xray/geoip.dat` |
| bi | 104 | `xray/geoip-country/bi.json`<br>`xray/geoip.dat` |
| bj | 161 | `xray/geoip-country/bj.json`<br>`xray/geoip.dat` |
| bl | 66 | `xray/geoip-country/bl.json`<br>`xray/geoip.dat` |
| bm | 249 | `xray/geoip-country/bm.json`<br>`xray/geoip.dat` |
| bn | 188 | `xray/geoip-country/bn.json`<br>`xray/geoip.dat` |
| bo | 427 | `xray/geoip-country/bo.json`<br>`xray/geoip.dat` |
| bq | 55 | `xray/geoip-country/bq.json`<br>`xray/geoip.dat` |
| br | 23208 | `xray/geoip-country/br.json`<br>`xray/geoip.dat` |
| bs | 217 | `xray/geoip-country/bs.json`<br>`xray/geoip.dat` |
| bt | 214 | `xray/geoip-country/bt.json`<br>`xray/geoip.dat` |
| bv | 16 | `xray/geoip-country/bv.json`<br>`xray/geoip.dat` |
| bw | 213 | `xray/geoip-country/bw.json`<br>`xray/geoip.dat` |
| by | 608 | `xray/geoip-country/by.json`<br>`xray/geoip.dat` |
| bz | 278 | `xray/geoip-country/bz.json`<br>`xray/geoip.dat` |
| ca | 63439 | `xray/geoip-country/ca.json`<br>`xray/geoip.dat` |
| cc | 42 | `xray/geoip-country/cc.json`<br>`xray/geoip.dat` |
| cd | 302 | `xray/geoip-country/cd.json`<br>`xray/geoip.dat` |
| cf | 92 | `xray/geoip-country/cf.json`<br>`xray/geoip.dat` |
| cg | 156 | `xray/geoip-country/cg.json`<br>`xray/geoip.dat` |
| ch | 57020 | `xray/geoip-country/ch.json`<br>`xray/geoip.dat` |
| ci | 430 | `xray/geoip-country/ci.json`<br>`xray/geoip.dat` |
| ck | 76 | `xray/geoip-country/ck.json`<br>`xray/geoip.dat` |
| cl | 3180 | `xray/geoip-country/cl.json`<br>`xray/geoip.dat` |
| cm | 259 | `xray/geoip-country/cm.json`<br>`xray/geoip.dat` |
| cn | 15353 | `xray/geoip-country/cn.json`<br>`xray/geoip.dat` |
| co | 5050 | `xray/geoip-country/co.json`<br>`xray/geoip.dat` |
| cr | 846 | `xray/geoip-country/cr.json`<br>`xray/geoip.dat` |
| cu | 243 | `xray/geoip-country/cu.json`<br>`xray/geoip.dat` |
| cv | 167 | `xray/geoip-country/cv.json`<br>`xray/geoip.dat` |
| cw | 232 | `xray/geoip-country/cw.json`<br>`xray/geoip.dat` |
| cx | 46 | `xray/geoip-country/cx.json`<br>`xray/geoip.dat` |
| cy | 1363 | `xray/geoip-country/cy.json`<br>`xray/geoip.dat` |
| cz | 8811 | `xray/geoip-country/cz.json`<br>`xray/geoip.dat` |
| de | 56669 | `xray/geoip-country/de.json`<br>`xray/geoip.dat` |
| dj | 241 | `xray/geoip-country/dj.json`<br>`xray/geoip.dat` |
| dk | 4389 | `xray/geoip-country/dk.json`<br>`xray/geoip.dat` |
| dm | 108 | `xray/geoip-country/dm.json`<br>`xray/geoip.dat` |
| do | 1296 | `xray/geoip-country/do.json`<br>`xray/geoip.dat` |
| dz | 312 | `xray/geoip-country/dz.json`<br>`xray/geoip.dat` |
| ec | 1434 | `xray/geoip-country/ec.json`<br>`xray/geoip.dat` |
| ee | 2455 | `xray/geoip-country/ee.json`<br>`xray/geoip.dat` |
| eg | 757 | `xray/geoip-country/eg.json`<br>`xray/geoip.dat` |
| eh | 27 | `xray/geoip-country/eh.json`<br>`xray/geoip.dat` |
| er | 79 | `xray/geoip-country/er.json`<br>`xray/geoip.dat` |
| es | 17979 | `xray/geoip-country/es.json`<br>`xray/geoip.dat` |
| et | 148 | `xray/geoip-country/et.json`<br>`xray/geoip.dat` |
| fi | 5512 | `xray/geoip-country/fi.json`<br>`xray/geoip.dat` |
| fj | 162 | `xray/geoip-country/fj.json`<br>`xray/geoip.dat` |
| fk | 93 | `xray/geoip-country/fk.json`<br>`xray/geoip.dat` |
| fm | 96 | `xray/geoip-country/fm.json`<br>`xray/geoip.dat` |
| fo | 116 | `xray/geoip-country/fo.json`<br>`xray/geoip.dat` |
| fr | 33553 | `xray/geoip-country/fr.json`<br>`xray/geoip.dat` |
| ga | 174 | `xray/geoip-country/ga.json`<br>`xray/geoip.dat` |
| gb | 63862 | `xray/geoip-country/gb.json`<br>`xray/geoip.dat` |
| gd | 153 | `xray/geoip-country/gd.json`<br>`xray/geoip.dat` |
| ge | 694 | `xray/geoip-country/ge.json`<br>`xray/geoip.dat` |
| gf | 134 | `xray/geoip-country/gf.json`<br>`xray/geoip.dat` |
| gg | 195 | `xray/geoip-country/gg.json`<br>`xray/geoip.dat` |
| gh | 474 | `xray/geoip-country/gh.json`<br>`xray/geoip.dat` |
| gi | 178 | `xray/geoip-country/gi.json`<br>`xray/geoip.dat` |
| gl | 168 | `xray/geoip-country/gl.json`<br>`xray/geoip.dat` |
| gm | 128 | `xray/geoip-country/gm.json`<br>`xray/geoip.dat` |
| gn | 160 | `xray/geoip-country/gn.json`<br>`xray/geoip.dat` |
| gp | 178 | `xray/geoip-country/gp.json`<br>`xray/geoip.dat` |
| gq | 104 | `xray/geoip-country/gq.json`<br>`xray/geoip.dat` |
| gr | 1788 | `xray/geoip-country/gr.json`<br>`xray/geoip.dat` |
| gs | 50 | `xray/geoip-country/gs.json`<br>`xray/geoip.dat` |
| gt | 773 | `xray/geoip-country/gt.json`<br>`xray/geoip.dat` |
| gu | 341 | `xray/geoip-country/gu.json`<br>`xray/geoip.dat` |
| gw | 89 | `xray/geoip-country/gw.json`<br>`xray/geoip.dat` |
| gy | 123 | `xray/geoip-country/gy.json`<br>`xray/geoip.dat` |
| hk | 18824 | `xray/geoip-country/hk.json`<br>`xray/geoip.dat` |
| hm | 26 | `xray/geoip-country/hm.json`<br>`xray/geoip.dat` |
| hn | 772 | `xray/geoip-country/hn.json`<br>`xray/geoip.dat` |
| hr | 850 | `xray/geoip-country/hr.json`<br>`xray/geoip.dat` |
| ht | 155 | `xray/geoip-country/ht.json`<br>`xray/geoip.dat` |
| hu | 2150 | `xray/geoip-country/hu.json`<br>`xray/geoip.dat` |
| id | 11208 | `xray/geoip-country/id.json`<br>`xray/geoip.dat` |
| ie | 9511 | `xray/geoip-country/ie.json`<br>`xray/geoip.dat` |
| il | 3458 | `xray/geoip-country/il.json`<br>`xray/geoip.dat` |
| im | 417 | `xray/geoip-country/im.json`<br>`xray/geoip.dat` |
| in | 19599 | `xray/geoip-country/in.json`<br>`xray/geoip.dat` |
| io | 56 | `xray/geoip-country/io.json`<br>`xray/geoip.dat` |
| iq | 1041 | `xray/geoip-country/iq.json`<br>`xray/geoip.dat` |
| ir | 3120 | `xray/geoip-country/ir.json`<br>`xray/geoip.dat` |
| is | 704 | `xray/geoip-country/is.json`<br>`xray/geoip.dat` |
| it | 12182 | `xray/geoip-country/it.json`<br>`xray/geoip.dat` |
| je | 353 | `xray/geoip-country/je.json`<br>`xray/geoip.dat` |
| jm | 335 | `xray/geoip-country/jm.json`<br>`xray/geoip.dat` |
| jo | 452 | `xray/geoip-country/jo.json`<br>`xray/geoip.dat` |
| jp | 31168 | `xray/geoip-country/jp.json`<br>`xray/geoip.dat` |
| ke | 1452 | `xray/geoip-country/ke.json`<br>`xray/geoip.dat` |
| kg | 383 | `xray/geoip-country/kg.json`<br>`xray/geoip.dat` |
| kh | 727 | `xray/geoip-country/kh.json`<br>`xray/geoip.dat` |
| ki | 115 | `xray/geoip-country/ki.json`<br>`xray/geoip.dat` |
| km | 97 | `xray/geoip-country/km.json`<br>`xray/geoip.dat` |
| kn | 150 | `xray/geoip-country/kn.json`<br>`xray/geoip.dat` |
| kp | 481 | `xray/geoip-country/kp.json`<br>`xray/geoip.dat` |
| kr | 7174 | `xray/geoip-country/kr.json`<br>`xray/geoip.dat` |
| kw | 458 | `xray/geoip-country/kw.json`<br>`xray/geoip.dat` |
| ky | 170 | `xray/geoip-country/ky.json`<br>`xray/geoip.dat` |
| kz | 1997 | `xray/geoip-country/kz.json`<br>`xray/geoip.dat` |
| la | 380 | `xray/geoip-country/la.json`<br>`xray/geoip.dat` |
| lb | 655 | `xray/geoip-country/lb.json`<br>`xray/geoip.dat` |
| lc | 147 | `xray/geoip-country/lc.json`<br>`xray/geoip.dat` |
| li | 364 | `xray/geoip-country/li.json`<br>`xray/geoip.dat` |
| lk | 1980 | `xray/geoip-country/lk.json`<br>`xray/geoip.dat` |
| lr | 171 | `xray/geoip-country/lr.json`<br>`xray/geoip.dat` |
| ls | 119 | `xray/geoip-country/ls.json`<br>`xray/geoip.dat` |
| lt | 1818 | `xray/geoip-country/lt.json`<br>`xray/geoip.dat` |
| lu | 1866 | `xray/geoip-country/lu.json`<br>`xray/geoip.dat` |
| lv | 1735 | `xray/geoip-country/lv.json`<br>`xray/geoip.dat` |
| ly | 206 | `xray/geoip-country/ly.json`<br>`xray/geoip.dat` |
| ma | 499 | `xray/geoip-country/ma.json`<br>`xray/geoip.dat` |
| mc | 216 | `xray/geoip-country/mc.json`<br>`xray/geoip.dat` |
| md | 1253 | `xray/geoip-country/md.json`<br>`xray/geoip.dat` |
| me | 265 | `xray/geoip-country/me.json`<br>`xray/geoip.dat` |
| mf | 90 | `xray/geoip-country/mf.json`<br>`xray/geoip.dat` |
| mg | 157 | `xray/geoip-country/mg.json`<br>`xray/geoip.dat` |
| mh | 79 | `xray/geoip-country/mh.json`<br>`xray/geoip.dat` |
| mk | 374 | `xray/geoip-country/mk.json`<br>`xray/geoip.dat` |
| ml | 146 | `xray/geoip-country/ml.json`<br>`xray/geoip.dat` |
| mm | 650 | `xray/geoip-country/mm.json`<br>`xray/geoip.dat` |
| mn | 468 | `xray/geoip-country/mn.json`<br>`xray/geoip.dat` |
| mo | 564 | `xray/geoip-country/mo.json`<br>`xray/geoip.dat` |
| mp | 65 | `xray/geoip-country/mp.json`<br>`xray/geoip.dat` |
| mq | 171 | `xray/geoip-country/mq.json`<br>`xray/geoip.dat` |
| mr | 127 | `xray/geoip-country/mr.json`<br>`xray/geoip.dat` |
| ms | 109 | `xray/geoip-country/ms.json`<br>`xray/geoip.dat` |
| mt | 509 | `xray/geoip-country/mt.json`<br>`xray/geoip.dat` |
| mu | 11082 | `xray/geoip-country/mu.json`<br>`xray/geoip.dat` |
| mv | 166 | `xray/geoip-country/mv.json`<br>`xray/geoip.dat` |
| mw | 212 | `xray/geoip-country/mw.json`<br>`xray/geoip.dat` |
| mx | 5785 | `xray/geoip-country/mx.json`<br>`xray/geoip.dat` |
| my | 3452 | `xray/geoip-country/my.json`<br>`xray/geoip.dat` |
| mz | 242 | `xray/geoip-country/mz.json`<br>`xray/geoip.dat` |
| na | 361 | `xray/geoip-country/na.json`<br>`xray/geoip.dat` |
| nc | 147 | `xray/geoip-country/nc.json`<br>`xray/geoip.dat` |
| ne | 186 | `xray/geoip-country/ne.json`<br>`xray/geoip.dat` |
| nf | 53 | `xray/geoip-country/nf.json`<br>`xray/geoip.dat` |
| ng | 1387 | `xray/geoip-country/ng.json`<br>`xray/geoip.dat` |
| ni | 231 | `xray/geoip-country/ni.json`<br>`xray/geoip.dat` |
| nl | 123198 | `xray/geoip-country/nl.json`<br>`xray/geoip.dat` |
| no | 4711 | `xray/geoip-country/no.json`<br>`xray/geoip.dat` |
| np | 693 | `xray/geoip-country/np.json`<br>`xray/geoip.dat` |
| nr | 77 | `xray/geoip-country/nr.json`<br>`xray/geoip.dat` |
| nu | 65 | `xray/geoip-country/nu.json`<br>`xray/geoip.dat` |
| nz | 3858 | `xray/geoip-country/nz.json`<br>`xray/geoip.dat` |
| om | 433 | `xray/geoip-country/om.json`<br>`xray/geoip.dat` |
| pa | 1011 | `xray/geoip-country/pa.json`<br>`xray/geoip.dat` |
| pe | 1977 | `xray/geoip-country/pe.json`<br>`xray/geoip.dat` |
| pf | 197 | `xray/geoip-country/pf.json`<br>`xray/geoip.dat` |
| pg | 294 | `xray/geoip-country/pg.json`<br>`xray/geoip.dat` |
| ph | 3236 | `xray/geoip-country/ph.json`<br>`xray/geoip.dat` |
| pk | 1831 | `xray/geoip-country/pk.json`<br>`xray/geoip.dat` |
| pl | 15657 | `xray/geoip-country/pl.json`<br>`xray/geoip.dat` |
| pm | 68 | `xray/geoip-country/pm.json`<br>`xray/geoip.dat` |
| pn | 32 | `xray/geoip-country/pn.json`<br>`xray/geoip.dat` |
| pr | 1727 | `xray/geoip-country/pr.json`<br>`xray/geoip.dat` |
| ps | 695 | `xray/geoip-country/ps.json`<br>`xray/geoip.dat` |
| pt | 2639 | `xray/geoip-country/pt.json`<br>`xray/geoip.dat` |
| pw | 82 | `xray/geoip-country/pw.json`<br>`xray/geoip.dat` |
| py | 541 | `xray/geoip-country/py.json`<br>`xray/geoip.dat` |
| qa | 468 | `xray/geoip-country/qa.json`<br>`xray/geoip.dat` |
| re | 348 | `xray/geoip-country/re.json`<br>`xray/geoip.dat` |
| ro | 4910 | `xray/geoip-country/ro.json`<br>`xray/geoip.dat` |
| rs | 1913 | `xray/geoip-country/rs.json`<br>`xray/geoip.dat` |
| ru | 23326 | `xray/geoip-country/ru.json`<br>`xray/geoip.dat` |
| rw | 206 | `xray/geoip-country/rw.json`<br>`xray/geoip.dat` |
| sa | 2242 | `xray/geoip-country/sa.json`<br>`xray/geoip.dat` |
| sb | 247 | `xray/geoip-country/sb.json`<br>`xray/geoip.dat` |
| sc | 892 | `xray/geoip-country/sc.json`<br>`xray/geoip.dat` |
| sd | 163 | `xray/geoip-country/sd.json`<br>`xray/geoip.dat` |
| se | 13208 | `xray/geoip-country/se.json`<br>`xray/geoip.dat` |
| sg | 63600 | `xray/geoip-country/sg.json`<br>`xray/geoip.dat` |
| sh | 65 | `xray/geoip-country/sh.json`<br>`xray/geoip.dat` |
| si | 1309 | `xray/geoip-country/si.json`<br>`xray/geoip.dat` |
| sj | 43 | `xray/geoip-country/sj.json`<br>`xray/geoip.dat` |
| sk | 1487 | `xray/geoip-country/sk.json`<br>`xray/geoip.dat` |
| sl | 177 | `xray/geoip-country/sl.json`<br>`xray/geoip.dat` |
| sm | 129 | `xray/geoip-country/sm.json`<br>`xray/geoip.dat` |
| sn | 183 | `xray/geoip-country/sn.json`<br>`xray/geoip.dat` |
| so | 177 | `xray/geoip-country/so.json`<br>`xray/geoip.dat` |
| sr | 141 | `xray/geoip-country/sr.json`<br>`xray/geoip.dat` |
| ss | 152 | `xray/geoip-country/ss.json`<br>`xray/geoip.dat` |
| st | 89 | `xray/geoip-country/st.json`<br>`xray/geoip.dat` |
| sv | 446 | `xray/geoip-country/sv.json`<br>`xray/geoip.dat` |
| sx | 75 | `xray/geoip-country/sx.json`<br>`xray/geoip.dat` |
| sy | 413 | `xray/geoip-country/sy.json`<br>`xray/geoip.dat` |
| sz | 136 | `xray/geoip-country/sz.json`<br>`xray/geoip.dat` |
| tc | 79 | `xray/geoip-country/tc.json`<br>`xray/geoip.dat` |
| td | 116 | `xray/geoip-country/td.json`<br>`xray/geoip.dat` |
| tf | 31 | `xray/geoip-country/tf.json`<br>`xray/geoip.dat` |
| tg | 125 | `xray/geoip-country/tg.json`<br>`xray/geoip.dat` |
| th | 3115 | `xray/geoip-country/th.json`<br>`xray/geoip.dat` |
| tj | 273 | `xray/geoip-country/tj.json`<br>`xray/geoip.dat` |
| tk | 66 | `xray/geoip-country/tk.json`<br>`xray/geoip.dat` |
| tl | 134 | `xray/geoip-country/tl.json`<br>`xray/geoip.dat` |
| tm | 107 | `xray/geoip-country/tm.json`<br>`xray/geoip.dat` |
| tn | 201 | `xray/geoip-country/tn.json`<br>`xray/geoip.dat` |
| to | 95 | `xray/geoip-country/to.json`<br>`xray/geoip.dat` |
| tr | 7712 | `xray/geoip-country/tr.json`<br>`xray/geoip.dat` |
| tt | 236 | `xray/geoip-country/tt.json`<br>`xray/geoip.dat` |
| tv | 106 | `xray/geoip-country/tv.json`<br>`xray/geoip.dat` |
| tw | 11104 | `xray/geoip-country/tw.json`<br>`xray/geoip.dat` |
| tz | 613 | `xray/geoip-country/tz.json`<br>`xray/geoip.dat` |
| ua | 6491 | `xray/geoip-country/ua.json`<br>`xray/geoip.dat` |
| ug | 415 | `xray/geoip-country/ug.json`<br>`xray/geoip.dat` |
| um | 35 | `xray/geoip-country/um.json`<br>`xray/geoip.dat` |
| us | 268012 | `xray/geoip-country/us.json`<br>`xray/geoip.dat` |
| uy | 312 | `xray/geoip-country/uy.json`<br>`xray/geoip.dat` |
| uz | 658 | `xray/geoip-country/uz.json`<br>`xray/geoip.dat` |
| va | 163 | `xray/geoip-country/va.json`<br>`xray/geoip.dat` |
| vc | 127 | `xray/geoip-country/vc.json`<br>`xray/geoip.dat` |
| ve | 1366 | `xray/geoip-country/ve.json`<br>`xray/geoip.dat` |
| vg | 385 | `xray/geoip-country/vg.json`<br>`xray/geoip.dat` |
| vi | 211 | `xray/geoip-country/vi.json`<br>`xray/geoip.dat` |
| vn | 3312 | `xray/geoip-country/vn.json`<br>`xray/geoip.dat` |
| vu | 145 | `xray/geoip-country/vu.json`<br>`xray/geoip.dat` |
| wf | 72 | `xray/geoip-country/wf.json`<br>`xray/geoip.dat` |
| ws | 99 | `xray/geoip-country/ws.json`<br>`xray/geoip.dat` |
| xk | 294 | `xray/geoip-country/xk.json`<br>`xray/geoip.dat` |
| ye | 143 | `xray/geoip-country/ye.json`<br>`xray/geoip.dat` |
| yt | 85 | `xray/geoip-country/yt.json`<br>`xray/geoip.dat` |
| za | 9481 | `xray/geoip-country/za.json`<br>`xray/geoip.dat` |
| zm | 254 | `xray/geoip-country/zm.json`<br>`xray/geoip.dat` |
| zw | 356 | `xray/geoip-country/zw.json`<br>`xray/geoip.dat` |
| zz | 18 | `xray/geoip-country/zz.json`<br>`xray/geoip.dat` |

## geoip-service（Loyalsoldier GEOIP 服务集，CC-BY-SA-4.0/GPL-3.0）

| label | 规则数 | 文件 |
|---|---:|---|
| cloudflare | 917 | `xray/geoip-service/cloudflare.json` |
| cloudfront | 249 | `xray/geoip-service/cloudfront.json` |
| facebook | 124 | `xray/geoip-service/facebook.json` |
| fastly | 95 | `xray/geoip-service/fastly.json` |
| google | 6733 | `xray/geoip-service/google.json` |
| netflix | 122 | `xray/geoip-service/netflix.json` |
| private | 28 | `xray/geoip-service/private.json` |
| telegram | 12 | `xray/geoip-service/telegram.json` |
| tor | 739 | `xray/geoip-service/tor.json` |
| twitter | 20 | `xray/geoip-service/twitter.json` |
