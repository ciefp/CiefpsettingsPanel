from Plugins.Plugin import PluginDescriptor
from Screens.Screen import Screen
from Screens.MessageBox import MessageBox
from Screens.ChoiceBox import ChoiceBox
from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.MenuList import MenuList
from Components.Button import Button
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from enigma import eConsoleAppContainer
from enigma import eTimer
import time
import urllib.request
import json
import os
import logging
import re
import shutil
import glob
import tarfile

# Postavljanje logovanja
logging.basicConfig(filename="/tmp/ciefp_install.log", level=logging.DEBUG, format="%(asctime)s - %(message)s")

# Verzija plugina
PLUGIN_VERSION = "7.6"

# URL za proveru verzije
VERSION_URL = "https://raw.githubusercontent.com/ciefp/CiefpsettingsPanel/refs/heads/main/version.txt"

# Fajl za čuvanje instaliranih plugina (perzistentna lokacija)
INSTALLED_PLUGINS_FILE = "/usr/lib/enigma2/python/Plugins/Extensions/CiefpsettingsPanel/ciefp_installed_plugins.txt"

# Privremena lokacija za backup fajla
BACKUP_PLUGINS_FILE = "/tmp/ciefp_installed_plugins_backup.txt"

# Direktorijum za proveru instaliranih plugina
EXTENSIONS_DIR = "/usr/lib/enigma2/python/Plugins/Extensions/"

# Privremeni direktorijum za raspakivanje tar.gz fajlova
TEMP_EXTRACT_DIR = "/tmp/tar_extract/"

# Komanda za ažuriranje plugina
UPDATE_COMMAND = "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpsettingsPanel/main/installer.sh -O - | /bin/sh"

# Komande za instalaciju raznih plugina
PLUGINS = {
    "############ ( CiefpSettings Plugins ) ############": "", 
    "CiefpPlugins": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpPlugins/main/installer.sh -O - | /bin/sh",
    "CiefpSettingsPanel": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpsettingsPanel/main/installer.sh -O - | /bin/sh",
    "CiefpSettingsDownloader": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSettingsDownloader/main/installer.sh -O - | /bin/sh",
    "CiefpsettingsMotor": "wget https://raw.githubusercontent.com/ciefp/CiefpsettingsMotor/main/installer.sh -O - | /bin/sh",
    "CiefpSelectSatellite": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSelectSatellite/main/installer.sh -O - | /bin/sh",
    "CiefpBouquetUpdater": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpBouquetUpdater/main/installer.sh -O - | /bin/sh",
    "CiefpChannelManager": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpChannelManager/main/installer.sh -O - | /bin/sh",
    "CiefpE2Converter": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpE2Converter/main/installer.sh -O - | /bin/sh",
    "CiefpSatelliteXmlEditor": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSatelliteXmlEditor/main/installer.sh -O - | /bin/sh",
    "CiefpIPTVBouquets": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpIPTVBouquets/main/installer.sh -O - | /bin/sh",
    "CiefpWhitelistStreamrelay": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpWhitelistStreamrelay/main/installer.sh -O - | /bin/sh",
    "CiefpSettingsStreamrelay PY3": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSettingsStreamrelay/main/installer.sh -O - | /bin/sh",
    "CiefpSettingsStreamrelay PY2": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSettingsStreamrelayPY2/main/installer.sh -O - | /bin/sh",
    "CiefpSettingsT2miAbertis": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSettingsT2miAbertis/main/installer.sh -O - | /bin/sh",
    "CiefpSettingsT2miAbertisOpenPLi": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSettingsT2miAbertisOpenPLi/main/installer.sh -O - | /bin/sh",
    "CiefpScreenGrab": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpScreenGrab/main/installer.sh -O - | /bin/sh",
    "CiefpMojTvEPG": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpMojTvEPG/main/installer.sh -O - | /bin/sh",
    "CiefpTvProgram": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpTvProgram/main/installer.sh -O - | /bin/sh",
    "CiefpTvProgramSK": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpTvProgramSK/main/installer.sh -O - | /bin/sh",
    "CiefpTvProgramA1HR": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpTvProgramA1HR/main/installer.sh -O - | /bin/sh",
    "CiefpTvTodayDE": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpTvTodayDE/main/installer.sh -O - | /bin/sh",
    "CiefpEPGshare ": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpEPGshare/main/installer.sh -O - | /bin/sh",
    "CiefpTvProgramSBB": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpTvProgramSBB/main/installer.sh -O - | /bin/sh",
    "CiefpOscamEditor": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpOscamEditor/main/installer.sh -O - | /bin/sh",
    "CiefpSatelliteAnalyzer": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSatelliteAnalyzer/main/installer.sh -O - | /bin/sh",
    "CiefpOpenDirectories": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpOpenDirectories/main/installer.sh -O - | /bin/sh",
    "CiefpTMDBSearch": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpTMDBSearch/main/installer.sh -O - | /bin/sh",
    "CiefpVibes": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpVibes/main/installer.sh -O - | /bin/sh",
    "CiefpKingSat": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpKingSat/main/installer.sh -O - | /bin/sh",
    "CiefpParabolaCZ": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpParabolaCZ/main/installer.sh -O - | /bin/sh",
    "CiefpRottenTomatoes": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpRottenTomatoes/main/installer.sh -O - | /bin/sh",
    "CiefpOpenSubtitles": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpOpenSubtitles/main/installer.sh -O - | /bin/sh",
    "CiefpSRTplayer": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSRTplayer/main/installer.sh -O - | /bin/sh",
    "CiefpEasySetup": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpEasySetup/main/installer.sh -O - | /bin/sh",
    "CiefpBackup": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpBackup/main/installer.sh -O - | /bin/sh",
    "CiefpPicturePlayer": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpPicturePlayer/main/installer.sh -O - | /bin/sh",
    "CiefpVideoPlayer": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpVideoPlayer/main/installer.sh -O - | /bin/sh",
    "CiefpYouTube": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpYouTube/main/installer.sh -O - | /bin/sh",
    "CiefpE2editor": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/Ciefpe2editor/main/installer.sh -O - | /bin/sh",
    "CiefpBootlogo": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpBootlogo/main/installer.sh -O - | /bin/sh",
    "CiefpPiconManager": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpPiconManager/main/installer.sh -O - | /bin/sh",
    "CiefpSignalInfo": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSignalInfo/main/installer.sh -O - | /bin/sh",
    "CiefpEPGinfo": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpEPGinfo/main/installer.sh -O - | /bin/sh",
    "CiefpChannelHistory": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpChannelHistory/main/installer.sh -O - | /bin/sh",
    "CiefpXfiles": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpXfiles/main/installer.sh -O - | /bin/sh",
    "CiefpSfiles": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpSfiles/main/installer.sh -O - | /bin/sh",
    "CiefpAIAssistant": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/CiefpAIAssistant/main/installer.sh -O - | /bin/sh",
    "TitloviBrowser": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/TitloviBrowser/main/installer.sh -O - | /bin/sh",
    "WebCamE2PrenjSF": "wget -q --no-check-certificate https://raw.githubusercontent.com/ciefp/WebCamE2PrenjSF/main/installer.sh -O - | /bin/sh",
    "############ ( KiddaC Plugins ) ############": "",
    "Estalker": "wget https://github.com/emilnabil/download-plugins/raw/refs/heads/main/EStalker/EStalker.sh -O - | /bin/sh",
    "X-Streamity": "wget https://raw.githubusercontent.com/biko-73/xstreamity/main/installer.sh -qO - | /bin/sh",
    "XKlass": "wget https://dreambox4u.com/emilnabil237/plugins/xklass/installer.sh -O - | /bin/sh",
    "JediMakerXtream": "wget https://raw.githubusercontent.com/biko-73/JediMakerXtream/main/installer.sh -qO - | /bin/sh",
    "JediEpgExtream": "wget https://dreambox4u.com/emilnabil237/plugins/jediepgextream/installer.sh  -O - | /bin/sh",
    "BouquetMakerXtream": "wget http://dreambox4u.com/emilnabil237/plugins/BouquetMakerXtream/installer.sh -O - | /bin/sh",
    "############ ( Lululla Plugins ) ############": "",
    "Astrosky": "wget -q --no-check-certificate https://raw.githubusercontent.com/OwnerPlugins/astrosky/main/installer.sh -O - | /bin/sh",
    "TVGarden": "wget -q --no-check-certificate https://raw.githubusercontent.com/OwnerPlugins/TVGarden/main/installer.sh -O - | /bin/sh",
    "RaiPlay": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/RaiPlay/main/installer.sh -O - | /bin/sh",
    "############ ( Panels ) ############": "", 
    "Ciefp-Panel mod Emil Nabil": "wget -q --no-check-certificate https://github.com/emilnabil/download-plugins/raw/refs/heads/main/Ciefp-Panel/Ciefp-Panel.sh -O - | /bin/sh",
    "AjPanel": "wget https://raw.githubusercontent.com/biko-73/AjPanel/main/installer.sh -O - | /bin/sh",
    "Linuxsat Panel": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/LinuxsatPanel/main/installer.sh -O - | /bin/sh",
    "Levi45Addons": "wget https://dreambox4u.com/emilnabil237/plugins/levi45-addonsmanager/installer.sh -O - | /bin/sh",
    "SmartAddonsPanel": "wget https://raw.githubusercontent.com/emilnabil/download-plugins/refs/heads/main/SmartAddonspanel/smart-Panel.sh -O - | /bin/sh",
    "MagicPanel": "wget -q --no-check-certificate https://raw.githubusercontent.com/Ham-ahmed/pro/refs/heads/main/MagicPanelPro-v6.5_install.sh -O - | /bin/sh",
    "EliesatPanel": "wget https://raw.githubusercontent.com/eliesat/eliesatpanel/main/installer.sh -O - | /bin/sh",
    "Panel Lite By Emil Nabil": "wget https://dreambox4u.com/emilnabil237/plugins/ajpanel/new/emil-panel-lite.sh -O - | /bin/sh",
    "Emil Panel": "wget https://github.com/emilnabil/download-plugins/raw/refs/heads/main/EmilPanel/emilpanel.sh -O - | /bin/sh",
    "Epanel": "wget https://dreambox4u.com/emilnabil237/plugins/epanel/installer.sh -O - | /bin/sh",
    "SatVenusPanel": "wget https://dreambox4u.com/emilnabil237/plugins/satvenuspanel/installer.sh -O - | /bin/sh",
    "Tspanel": "wget https://dreambox4u.com/emilnabil237/plugins/tspanel/installer.sh -O - | /bin/sh",
    "TV Addon": "wget https://dreambox4u.com/emilnabil237/plugins/tvaddon/installer.sh -O - | /bin/sh",
    "############ ( IPTV Plugins Stalker Xtream) ############": "",
    "XtreamNew": "wget -q --no-check-certificate https://raw.githubusercontent.com/ahmedhussein4342-lgtm/XtreamNew/main/install_xtreamnew.sh -O - | /bin/sh",
    "XtreamNew 2": "wget -q --no-check-certificate https://raw.githubusercontent.com/ahmedhussein4342-lgtm/XtreamNew/main/install_xtreamnew.sh?cb=$(date +%s) -O - | /bin/sh",
    "Ultra Stalker": "wget -qO- https://raw.githubusercontent.com/K3bOra/-UltraStalker/main/install.sh |/bin/sh",
    "TiviMate": "wget -qO- https://raw.githubusercontent.com/opesboy/TiviMateE2/main/install.sh | sh",
    "TiviMate Manager": "wget -qO- https://raw.githubusercontent.com/opesboy/TiviMateManager/main/install.sh | sh",
    "TiviHome": "wget -qO- https://raw.githubusercontent.com/opesboy/TiviHome/main/installer.sh | sh",
    "Multistalker Pro": "wget -q --no-check-certificate https://dreambox4u.com/emilnabil237/plugins/MultiStalkerPro/installer.sh -O - | /bin/sh",
    "Multistalker Pro 1.2 ATV": "wget https://raw.githubusercontent.com/Ham-ahmed/2125/refs/heads/main/multi-stalkerpro_Atv-py3.-12-8.sh -O - | /bin/sh", 
    "XCplugin": "wget https://raw.githubusercontent.com/MOHAMED19OS/Download/main/XC-Code/installer.sh -qO - | /bin/sh",
    "XPortal": "wget -q --no-check-certificate https://raw.githubusercontent.com/azroukarim/XPortal/refs/heads/main/install_xportal.sh -O - | /bin/sh",
    "Luka TV": "wget -qO - https://raw.githubusercontent.com/popking159/LukaTV/refs/heads/main/myinstaller.sh | /bin/sh",
    "LukaConnect": "wget -qO - https://raw.githubusercontent.com/popking159/lukaconnect/refs/heads/main/myinstaller.sh | /bin/sh",
    "############ ( IPTV Plugins ) ############": "",
    "Archimede-M3UConverter": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/Archimede-M3UConverter/main/installer.sh -O - | /bin/sh",  
    "StalkerPortalConverter": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/StalkerPortalConverter/main/installer.sh -O - | /bin/sh",
    "IPTV-Dream": "wget -q --no-check-certificate https://raw.githubusercontent.com/OliOli2013/IPTV-Dream-Plugin/main/installer.sh -O - | /bin/sh",
    "Vavoo": "wget -qO- --no-check-certificate https://gitlab.com/MOHAMED_OS/dz_store/-/raw/main/Vavoo_Stream/online-setup | bash",
    "vavoo_1.15": "wget https://dreambox4u.com/emilnabil237/plugins/vavoo/installer.sh -O - | /bin/sh", 
    "Vavoo Maker": "wget https://raw.githubusercontent.com/Ham-ahmed/283/refs/heads/main/vavoo-maker_1.0.sh -O - | /bin/sh",
    "E2iPlayer": "wget --no-check-certificate https://gitlab.com/MOHAMED_OS/e2iplayer/-/raw/main/install-e2iplayer.sh?inline=false -qO - | /bin/sh",
    "E2m3u2Bouquet": "wget https://dreambox4u.com/emilnabil237/plugins/e2m3u2bouquet/installer.sh -O - | /bin/sh",
    "HasBahCa": "wget https://raw.githubusercontent.com/MOHAMED19OS/Download/main/HasBahCa/installer.sh -qO - | /bin/sh",
    "PlutoTV": "wget https://raw.githubusercontent.com/MOHAMED19OS/Download/main/PlutoTV/installer.sh -qO - | /bin/sh",
    "MyStreamer": "wget -qO - https://raw.githubusercontent.com/popking159/MyStreamer/refs/heads/main/myinstaller.sh | /bin/sh",
    "MyHits": "wget -qO - https://raw.githubusercontent.com/popking159/myhits/refs/heads/main/myinstaller.sh | /bin/sh",
    "Ultra Audio": "wget -qO- https://raw.githubusercontent.com/K3bOra/UltraAudio/main/install.sh | /bin/sh",
    "Ipaudiopro": "wget -q --no-check-certificate https://raw.githubusercontent.com/popking159/ipaudio/main/installer-ipaudio.sh -O - | bash",
    "############ ( Sport Plugins ) ############": "", 
    "SimplySports": "cd /usr/lib/enigma2/python/Plugins/Extensions && rm -rf SimplySports && wget --no-check-certificate https://github.com/Ahmed-Mohammed-Abbas/SimplySports/archive/refs/heads/main.zip -O SimplySports.zip && unzip SimplySports.zip && mv SimplySports-main SimplySports && rm SimplySports.zip && killall -9 enigma2",
    "TiviSport": "wget -qO- https://raw.githubusercontent.com/opesboy/TiviSport/main/install.sh | sh",
    "Footonsat": "wget https://dreambox4u.com/emilnabil237/plugins/FootOnsat/installer.sh -O - | /bin/sh",
    "FooTOnSat Fairbird": "wget https://raw.githubusercontent.com/fairbird/FootOnsat/main/Download/install.sh -O - | /bin/sh",
    "############ ( Subtitles Plugins ) ############": "", 
    "SubsSupport 1.8.0 MNASR": "wget -q --no-check-certificate https://github.com/popking159/ssupport/raw/main/subssupport-install.sh -O - | /bin/sh",
    "SubsSupport": "wget https://raw.githubusercontent.com/biko-73/SubsSupport/main/installer.sh -qO - | /bin/sh",
    "SubsSupportPro": "wget -q --no-check-certificate https://github.com/popking159/SubsSupportPro/raw/main/subssupportpro-install.sh -O - | /bin/sh",
    "A.I. Powered Translation 2.0": "wget https://github.com/milanello13/aisubtitles/releases/download/v2.0/enigma2-plugin-extensions-aisubtitles_v2.0_all.ipk",
    "aisubtitles": "wget https://raw.githubusercontent.com/milanello13/aisubtitles/main/installer.sh -O - | /bin/sh",
    "AISubtitles": "wget https://github.com/emilnabil/download-plugins/raw/refs/heads/main/AISubtitles/AISubtitles.sh -O - | /bin/sh",
    "TranslateAI": "wget https://raw.githubusercontent.com/Ham-ahmed/TranslateAI/refs/heads/main/TranslateAI_plugin.sh -O - | /bin/sh",
    "############ ( Openatv FEED ) ############": "", 
    "OpenATV softcamfeed": "wget -O - -q http://updates.mynonpublic.com/oea/feed | bash",
    "OpenATV Develop feed": "wget -O - -q https://feeds2.mynonpublic.com/devel-feed | bash",
    "############ ( Plugins Weather ) ############": "", 
    "OAWeather": "wget https://raw.githubusercontent.com/Ham-ahmed/Plugin/main/oaweather_3.2.1_all.sh -O - | /bin/sh",
    "The Weather": "wget https://raw.githubusercontent.com/biko-73/TheWeather/main/installer.sh -O - | /bin/sh",
    "############ ( Softcams,keys ) ############": "", 
    "KeyAdder": "wget -q --no-check-certificate https://raw.githubusercontent.com/fairbird/KeyAdder/main/installer.sh -O - |/bin/sh",
    "Auto DCW key add": "wget https://raw.githubusercontent.com/Ham-ahmed/294/refs/heads/main/auto-dcw-key-add_v1.0.5.sh -O - | /bin/sh",
    "E2BissKeyEditor": "wget https://raw.githubusercontent.com/ismail9875/E2BissKeyEditor/refs/heads/main/installer.sh -O - | /bin/sh",
    "BissFeedAutoKey": "wget https://raw.githubusercontent.com/emilnabil/bissfeed-autokey/main/installer.sh  -O - | /bin/sh",
    "FuryBiss": "wget -q --no-check-certificate https://raw.githubusercontent.com/islam-2412/FuryBiss/refs/heads/main/fury/installer.sh -O - | /bin/sh",
    "levi45-freeserver": "wget https://raw.githubusercontent.com/emil237/plugins/refs/heads/main/levi45-freeserver/levi45-freeserver.sh -O - | /bin/sh",
    "Simple-Zoom-Panel": "wget https://dreambox4u.com/emilnabil237/plugins/simple-zoom-panel/installer.sh -O - | /bin/sh", 
    "Ncam": "wget https://dreambox4u.com/emilnabil237/emu/installer-ncam.sh -O - | /bin/sh",
    "Ncam 13": "wget https://raw.githubusercontent.com/emilnabil/ncam/main/installer.sh -O - | /bin/sh",
    "Oscam-emu": "wget https://raw.githubusercontent.com/emilnabil/oscam/main/installer.sh -O - | /bin/sh",
    "Oscam": "wget https://dreambox4u.com/emilnabil237/emu/installer-oscam.sh -O - | /bin/sh",
    "Oscam-11.726-by-lenuxsat": "wget https://dreambox4u.com/emilnabil237/emu/oscam-by-lenuxsat/installer.sh -O - | /bin/sh",
    "oscamicam": "wget https://dreambox4u.com/emilnabil237/emu/installer-oscamicam.sh -O - | /bin/sh",
    "Ncam fairman": "wget https://dreambox4u.com/emilnabil237/emu/installer-ncam.sh -O - | /bin/sh",
    "Oscam Emu biko-73": "wget https://raw.githubusercontent.com/biko-73/OsCam_EMU/main/installer.sh -O - | /bin/sh",
    "Moviecam": "wget https://cutt.ly/Lw6Q9dsi --no-check-certificate -O - | /bin/sh",
    "Cccam": "wget https://dreambox4u.com/emilnabil237/emu/installer-cccam.sh  -O - | /bin/sh",
    "FreeServerCCcam": "wget https://ia803104.us.archive.org/0/items/freecccamserver/installer.sh -qO - | /bin/sh",
    "Stalker portal free": "wget -O /home/stalker.conf https://raw.githubusercontent.com/karimSATPRO/Portal-100mag/main/stalker.conf",
    "Reader Manager": "wget -qO- https://raw.githubusercontent.com/ismail9875/ReaderManager/main/installer.sh | /bin/sh",
    "############ ( Plugins ) ############": "", 
    "ONEupdater": "wget https://raw.githubusercontent.com/Sat-Club/ONEupdaterE2/main/installer.sh -O - | /bin/sh",
    "RaedQuickSignal": "wget https://raw.githubusercontent.com/fairbird/RaedQuickSignal/main/installer.sh -O - | /bin/sh",
    "NewVirtualKeyBoard": "wget https://raw.githubusercontent.com/fairbird/NewVirtualKeyBoard/main/installer.sh -O - | /bin/sh",
    "Astronomy": "wget https://raw.githubusercontent.com/emilnabil/download-plugins/refs/heads/main/astronomy/installer.sh -O - | /bin/sh", 
    "Youtube": "wget https://raw.githubusercontent.com/MOHAMED19OS/Download/main/YouTube/installer.sh -qO - | /bin/sh",
    "levi45-settings": "wget https://dreambox4u.com/emilnabil237/plugins/levi45-settings/levi45-settings.sh -O - | /bin/sh",
    "LastScanned Analyzer": "wget -qO- https://raw.githubusercontent.com/andrejicd/Last-Scanned-Analyzer/refs/heads/main/installer.sh | sh",
    "OpenMultiboot_1.3": "wget https://raw.githubusercontent.com/emil237/openmultiboot/main/installer.sh  -O - | /bin/sh",
    "Levi45MulticamManager": "wget https://dreambox4u.com/emilnabil237/plugins/levi45multicammanager/installer.sh -O - | /bin/sh",
    "ChocholousekPicons": "https://github.com/s3n0/e2plugins/raw/master/ChocholousekPicons/online-setup -qO - | bash -s install",
    "Aj Panel custom menu": "wget https://raw.githubusercontent.com/biko-73/AjPanel/main/AJPanel_custom_menu_installer.sh -O - | /bin/sh",
    "Plugins by Emil Nabil": "wget --no-check-certificate -O library-plugins.sh https://raw.githubusercontent.com/emil237/download-plugins/main/library-plugins.sh && bash library-plugins.sh",
    "Zip2Pkg by Emil Nabil": "wget https://raw.githubusercontent.com/emilnabil/download-plugins/refs/heads/main/Zip2Pkg/installer.sh -O - | /bin/sh",
    "IP Audio Pro": "wget -qO- --no-check-certificate https://gitlab.com/MOHAMED_OS/dz_store/-/raw/main/IPaudioPro/online-setup | bash",
    "IP To Sat": "wget -qO- --no-check-certificate https://gitlab.com/MOHAMED_OS/dz_store/-/raw/main/IPtoSAT/online-setup | bash",
    "XtraEvante": "wget https://github.com/digiteng/xtra/raw/main/xtraEvent.sh -qO - | /bin/sh",
    "E2iPlayer_TSIPlayer": "wget https://raw.githubusercontent.com/MOHAMED19OS/Download/main/E2IPLAYER_TSiplayer/installer.sh -qO - | /bin/sh",
    "Satelliweb live feeds ": "wget -q --no-check-certificate http://dreambox4u.com/dreamarabia/Satelliweb_e2/install_satelliweb_test.sh -O - | bash",
    "feeds-finder": "wget https://dreambox4u.com/emilnabil237/plugins/feeds-finder/installer.sh  -O - | /bin/sh",
    "ShootYourScreen-Py3": "wget -q --no-check-certificate https://raw.githubusercontent.com/emil237/ShootYourScreen-Py3/main/ShootYourScreen-py3.sh -O - | /bin/sh",
    "WiFi-Manager": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/WiFi-Manager/main/installer.sh -O - | /bin/sh",
    "tvManager": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/tvManager/main/installer.sh -O - | /bin/sh",
    "EPGImport-99": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/EPGImport-99/main/installer_source.sh -O - | /bin/bash",
    "apod": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/apod/main/installer.sh -O - | /bin/sh",
    "WorldCam": "wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/WorldCam/main/installer.sh -O - | /bin/sh",
    "############ ( Skins ) ############": "", 
    "MADMAX IMPOSSIBLE SKIN OPENATV": "wget https://bit.ly/3cg1664 -qO - | /usr/bin/python",
    "BO-HLALA FHD SKIN": "wget https://raw.githubusercontent.com/biko-73/TeamNitro/main/script/installerB.sh -O - | /bin/sh",
    "Metrix-FHD Skin": "wget http://ipkinstall.ath.cx/ipk-install/MetrixFHD/MetrixFHD.sh -qO - | /bin/sh",
    "Red-Dragon-FHD Skin": "wget https://raw.githubusercontent.com/biko-73/TeamNitro/main/script/installerD.sh -O - | /bin/sh",
    "Nitro AdvanceFHD Skin": "wget https://raw.githubusercontent.com/biko-73/NitroAdvanceFHD/main/installer.sh -qO - | /bin/sh",
    "Desert skin": "wget https://raw.githubusercontent.com/biko-73/TeamNitro/main/script/installerDs.sh -O - | /bin/sh",
    "Maxy-FHD": "wget -q --no-check-certificate https://raw.githubusercontent.com/popking159/skins/refs/heads/main/maxyatv/installer.sh -O - | /bin/sh", 
    "Fury-FHD": "wget -q --no-check-certificate https://raw.githubusercontent.com/islam-2412/IPKS/refs/heads/main/fury/installer.sh -O - | /bin/sh",
    "Luka-FHD": "wget -q --no-check-certificate https://raw.githubusercontent.com/popking159/skins/refs/heads/main/lukaatv/installer.sh -O - | /bin/sh",
    "XDREAMY skin": "wget -q --no-check-certificate https://raw.githubusercontent.com/Insprion80/Skins/main/xDreamy/installer.sh -O - | /bin/sh",
    "Al Ayam FHD skin": "wget https://raw.githubusercontent.com/biko-73/TeamNitro/main/script/installerAL.sh -O - | /bin/sh",
    "AGLARE-FHD": "wget -q --no-check-certificate https://raw.githubusercontent.com/popking159/skins/refs/heads/main/aglareatv/installer.sh -O - | /bin/sh",
    "Aglare": "wget -qO- --no-check-certificate https://gitlab.com/MOHAMED_OS/dz_store/-/raw/main/Aglare/online-setup | bash",
    "############ ( Tools ) ############": "", 
    "update": "opkg update",
    "astra-sm": "opkg install astra-sm",
    "reboot": "reboot",
    "restartEnigma2": "killall -9 enigma2",
    "Wget": "opkg install wget",
    "Curl": "opkg install curl",
    "lxml": "opkg install python3-lxml",
    "yt-dlp": "opkg install yt-dlp",
    "ffmpeg": "opkg install ffmpeg",
    "gstplayer": "opkg install gstplayer",
    "Streamlink": "opkg install streamlink",
    "Streamlinksrv": "opkg install streamlinksrv",
    "dabstreamer": "opkg install dabstreamer",
    "py3 requests": "opkg install python3-requests",
    "py3 Bs4": "opkg install python3-beautifulsoup4",
    "eti_tools": "opkg install eti-tools",
    "dvbsnoop": "opkg install dvbsnoop",
    "stop enigma2 and network": "init 1",
    "stop enigma2": "init 2",
    "Starts Enigma2 normally": "init 3",
    "stop enigma2": "init 4",
    "stop enigma2": "init 5",
    "Reboots Enigma2": "init 6",
    "Deep Standby": "init 0",
}

class CiefpPluginManager(Screen):
    skin = """
    <screen name="CiefpPluginManager" position="center,center" size="1920,1080" backgroundColor="#011a2e">
        <widget name="separator0" position="0,10" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />  
        <!-- NASLOV -->
        <widget name="channel_title" position="0,20" size="1920,60" font="Bold;42" 
            halign="center" valign="center" backgroundColor="#012e01" foregroundColor="#FFFFFF" 
            transparent="0" zPosition="2" />
        <widget name="separator1" position="0,90" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />   
        <widget name="menu" position="20,100" size="1350,800" scrollbarMode="showOnDemand" itemHeight="40" font="Regular;30" backgroundColor="#011a2e"/>
        <widget name="background" position="1400,100" size="500,800" pixmap="/usr/lib/enigma2/python/Plugins/Extensions/CiefpsettingsPanel/pluginmanager.png" zPosition="-1" alphatest="on" />
        <widget name="separator2" position="0,900" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />
        <widget name="status" position="20,950" size="1100,40" transparent="1" font="Regular;24" halign="center" foregroundColor="#03ff0b" backgroundColor="#011a2e"/>
        <widget name="separator3" position="0,990" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />
        <widget name="key_red" position="20,1000" size="600,50" font="Bold;24" halign="center" backgroundColor="#9F1313" foregroundColor="#000000" />
        <widget name="key_green" position="640,1000" size="600,50" font="Bold;24" halign="center" backgroundColor="#1F771F" foregroundColor="#000000" />
        <widget name="key_blue" position="1260,1000" size="600,50" font="Bold;24" halign="center" backgroundColor="#13389F" foregroundColor="#000000" />
    </screen>
    """

    def __init__(self, session):
        self.session = session
        Screen.__init__(self, session)

        self["channel_title"] = Label("..:: Ciefp Plugin Manager ::..")
        self.installed_plugins = self.load_installed_plugins()
        self["menu"] = MenuList(self.installed_plugins)
        self["background"] = Pixmap()
        self["status"] = Label("Select a plugin with OK or Green, delete with Red")
        self["key_red"] = Button("Delete")
        self["key_green"] = Button("Select")
        self["key_blue"] = Button("Restart Enigma2")

        # Separatori
        self["separator0"] = Label()
        self["separator1"] = Label()
        self["separator2"] = Label()
        self["separator3"] = Label()

        self["actions"] = ActionMap(
            ["ColorActions", "SetupActions"],
            {
                "red": self.delete_plugin,
                "green": self.select_plugin,
                "blue": self.restart_enigma2,
                "ok": self.select_plugin,
                "cancel": self.close,
            },
        )

        self.container = eConsoleAppContainer()
        self.container.appClosed.append(self.delete_finished)

    def load_installed_plugins(self):
        """Load the list of installed plugins from the Extensions directory, excluding system plugins."""
        plugins = []
        extensions_dir = "/usr/lib/enigma2/python/Plugins/Extensions/"

        # Lista sistemskih plugina koji se ne prikazuju
        SYSTEM_PLUGINS = [
            "EMC", "FileCommander", "IMDb", "Setup", "MediaPlayer",
            "MediaScanner", "MyMetrixLite", "OpenWebif", "PicturePlayer",
            "Programmlisten-Updater", "SoftwareManager", "Hotkey",
            "EPGImport", "AutoBouquetsMaker"
        ]

        # Mapa za korisnički prijateljske nazive
        FOLDER_TO_NAME_MAP = {
            "Levi45Addons": "Levi45 Addons Manager",
            "tvaddon": "TV Addon",
            "SubsSupport": "SubsSupport 1.7.0-r18 Mnasr",
            "CiefpsettingsPanel": "CiefpSettingsPanel",
            "AJPanel": "AjPanel",
        }

        if not os.path.exists(extensions_dir):
            logging.warning(f"Extensions directory {extensions_dir} does not exist")
            return plugins

        for folder in os.listdir(extensions_dir):
            folder_path = os.path.join(extensions_dir, folder)
            if os.path.isdir(folder_path):
                if os.path.exists(os.path.join(folder_path, "__init__.py")) or \
                        os.path.exists(os.path.join(folder_path, "plugin.py")):
                    if folder not in SYSTEM_PLUGINS:
                        display_name = FOLDER_TO_NAME_MAP.get(folder, folder)
                        plugins.append(display_name)
                    else:
                        logging.debug(f"Skipping system plugin: {folder}")
                else:
                    logging.debug(f"Skipping {folder}: not a valid plugin directory")

        plugins.sort()
        return plugins

    def find_plugin_folder(self, plugin_name):
        """Pronalazi folder plugina u Extensions direktorijumu."""
        if not os.path.exists(EXTENSIONS_DIR):
            return None

        SYSTEM_PLUGINS = [
            "EMC", "FileCommander", "IMDb", "Setup", "MediaPlayer",
            "MediaScanner", "MyMetrixLite", "OpenWebif", "PicturePlayer",
            "Programmlisten-Updater", "SoftwareManager", "Hotkey",
            "EPGImport", "AutoBouquetsMaker"
        ]

        PLUGIN_FOLDER_MAP = {
            "Levi45 Addons Manager": "Levi45Addons",
            "TV Addon": "tvaddon",
            "SubsSupport 1.7.0-r18 Mnasr": "SubsSupport",
            "CiefpSettingsPanel": "CiefpsettingsPanel",
            "AjPanel": "AJPanel",
        }
        if plugin_name in PLUGIN_FOLDER_MAP:
            folder = PLUGIN_FOLDER_MAP[plugin_name]
            if folder in SYSTEM_PLUGINS:
                logging.warning(f"Cannot access system plugin folder: {folder}")
                return None
            if os.path.exists(os.path.join(EXTENSIONS_DIR, folder)):
                return folder

        normalized_name = re.sub(r'[\s\-\_]', '', plugin_name.lower())
        normalized_name = re.sub(r'\d+\.\d+\.\d+.*|r\d+', '', normalized_name)
        for folder in os.listdir(EXTENSIONS_DIR):
            if folder in SYSTEM_PLUGINS:
                continue
            normalized_folder = re.sub(r'[\s\-\_]', '', folder.lower())
            if normalized_folder == normalized_name or folder.lower() == plugin_name.lower():
                return folder
        return None

    def select_plugin(self):
        """Highlight the selected plugin."""
        current_index = self["menu"].getSelectionIndex()
        if current_index < len(self.installed_plugins):
            self["status"].setText(f"Selected: {self.installed_plugins[current_index]}")
        else:
            self["status"].setText("No plugin selected")

    def delete_plugin(self):
        """Delete the selected plugin after confirmation."""
        current_index = self["menu"].getSelectionIndex()
        if current_index >= len(self.installed_plugins):
            self["status"].setText("No plugin selected for deletion!")
            return

        plugin = self.installed_plugins[current_index]
        folder_name = self.find_plugin_folder(plugin)

        if not folder_name:
            logging.warning(f"Plugin {plugin} not found in {EXTENSIONS_DIR}")
            self.session.open(MessageBox, f"Plugin {plugin} directory not found or is a system plugin!",
                              MessageBox.TYPE_ERROR)
            return

        if folder_name == "CiefpsettingsPanel":
            self.session.open(MessageBox, "Cannot delete CiefpSettingsPanel!", MessageBox.TYPE_ERROR)
            return

        message = f"Do you want to delete the plugin = {folder_name}?"
        self.session.openWithCallback(
            lambda confirmed: self.confirm_delete(plugin, folder_name, confirmed),
            MessageBox,
            message,
            MessageBox.TYPE_YESNO
        )

    def confirm_delete(self, plugin, folder_name, confirmed):
        """Izvršava brisanje ako je korisnik potvrdio."""
        current_index = self["menu"].getSelectionIndex()
        if confirmed:
            plugin_path = os.path.join(EXTENSIONS_DIR, folder_name)
            logging.debug(f"Attempting to delete plugin directory: {plugin_path}")
            delete_command = f"sh -c 'rm -rf {plugin_path}'"
            self.container.execute(delete_command)
            os.system(f"opkg remove enigma2-plugin-extensions-{folder_name.lower()}")
        else:
            logging.debug(f"Deletion of plugin {plugin} canceled by user")
            self["status"].setText("Deletion canceled")

    def delete_finished(self, retval):
        """Handle completion of plugin deletion."""
        current_index = self["menu"].getSelectionIndex()
        if current_index >= len(self.installed_plugins):
            self["status"].setText("No plugin selected!")
            return

        plugin = self.installed_plugins[current_index]
        if retval == 0:
            logging.debug(f"Successfully deleted plugin: {plugin}")
            self["status"].setText(f"{plugin} deleted successfully!")
            del self.installed_plugins[current_index]
            self.installed_plugins = self.load_installed_plugins()
            self["menu"].setList(self.installed_plugins)
            self.session.open(MessageBox, f"The plugin {plugin} has been deleted. Please restart Enigma manually.",
                              MessageBox.TYPE_INFO, timeout=10)
        else:
            logging.error(f"Error deleting plugin {plugin}, retval: {retval}")
            self["status"].setText(f"Error deleting {plugin}! Check logs.")

    def restart_enigma2(self):
        """Restart Enigma2."""
        self.container.execute("init 4 && init 3")
        self.close()

class IPKInstaller(Screen):
    skin = """
    <screen name="CiefpPluginManager" position="center,center" size="1920,1080" backgroundColor="#011a2e">
        <widget name="separator0" position="0,10" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />  
        <!-- NASLOV -->
        <widget name="channel_title" position="0,20" size="1920,60" font="Bold;42" 
            halign="center" valign="center" backgroundColor="#012e01" foregroundColor="#FFFFFF" 
            transparent="0" zPosition="2" />
        <widget name="separator1" position="0,90" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />   
        <widget name="menu" position="20,100" size="1350,800" scrollbarMode="showOnDemand" itemHeight="40" font="Regular;30" backgroundColor="#011a2e"/>
        <widget name="background" position="1400,100" size="500,800" pixmap="/usr/lib/enigma2/python/Plugins/Extensions/CiefpsettingsPanel/ipkinstaler.png" zPosition="-1" alphatest="on" />
        <widget name="separator2" position="0,900" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />
        <widget name="status" position="20,950" size="1100,40" transparent="1" font="Regular;24" halign="center" foregroundColor="#03ff0b" backgroundColor="#011a2e"/>
        <widget name="separator3" position="0,990" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />
        <widget name="key_red" position="20,1000" size="600,50" font="Bold;24" halign="center" backgroundColor="#9F1313" foregroundColor="#000000" />
        <widget name="key_green" position="640,1000" size="600,50" font="Bold;24" halign="center" backgroundColor="#1F771F" foregroundColor="#000000" />
        <widget name="key_blue" position="1260,1000" size="600,50" font="Bold;24" halign="center" backgroundColor="#13389F" foregroundColor="#000000" />
    </screen>
    """

    def __init__(self, session):
        self.session = session
        Screen.__init__(self, session)

        self["channel_title"] = Label("..:: IPK, TAR.GZ and SH Installer ::..")
        self.selected_files = set()
        self.file_display_list = []
        self.files = []
        self.load_files()
        self["menu"] = MenuList(self.file_display_list)
        self["background"] = Pixmap()
        self["status"] = Label("Select files with OK, install with Green")
        self["key_red"] = Button("Exit")
        self["key_green"] = Button("Install Selected")
        self["key_yellow"] = Button("Yellow: --")
        self["key_blue"] = Button("Restart Enigma2")

        # Separatori
        self["separator0"] = Label()
        self["separator1"] = Label()
        self["separator2"] = Label()
        self["separator3"] = Label()

        self["actions"] = ActionMap(
            ["ColorActions", "SetupActions"],
            {
                "red": self.close,
                "green": self.start_installation,
                "yellow": self.no_action,
                "blue": self.restart_enigma2,
                "ok": self.toggle_selection,
                "cancel": self.close,
            },
        )

        self.container = eConsoleAppContainer()
        self.container.appClosed.append(self.install_finished)
        self.current_install_index = 0
        self.files_to_install = []
        self.current_package_name = None
        self.update_status()

    def no_action(self):
        """Placeholder za žuto dugme."""
        pass

    def load_files(self):
        """Učitaj listu .ipk, .tar.gz i .sh fajlova iz /tmp direktorijuma."""
        self.files = []
        self.file_display_list = []
        self.selected_files.clear()

        ipk_files = [os.path.basename(f) for f in glob.glob("/tmp/*.ipk") if os.path.isfile(f)]
        tar_gz_files = [os.path.basename(f) for f in glob.glob("/tmp/*.tar.gz") if os.path.isfile(f)]
        sh_files = [os.path.basename(f) for f in glob.glob("/tmp/*.sh") if os.path.isfile(f)]
        all_files = ipk_files + tar_gz_files + sh_files

        if not all_files:
            self.file_display_list = ["No IPK, TAR.GZ or SH files found"]
            return

        self.files = all_files
        self.file_display_list = [f"[ ] {f}" for f in all_files]

    def toggle_selection(self):
        """Označi ili ukloni oznaku sa trenutnog fajla."""
        current_index = self["menu"].getSelectionIndex()
        if current_index >= len(self.files) or not self.files:
            self["status"].setText("No file selected")
            return

        current_file = self.files[current_index]
        if current_file in self.selected_files:
            self.selected_files.remove(current_file)
            self.file_display_list[current_index] = f"[ ] {current_file}"
        else:
            self.selected_files.add(current_file)
            self.file_display_list[current_index] = f"[X] {current_file}"

        self["menu"].setList(self.file_display_list)
        self.update_status()

    def update_status(self):
        """Ažuriraj statusnu traku sa brojem selektovanih fajlova."""
        count = len(self.selected_files)
        if count == 0:
            self["status"].setText("Select files with OK, install with Green")
        elif count == 1:
            self["status"].setText("1 file selected")
        else:
            self["status"].setText(f"{count} files selected")

    def start_installation(self):
        """Start installing selected files one by one."""
        if not self.selected_files:
            self["status"].setText("No files selected!")
            return

        self.files_to_install = list(self.selected_files)
        self.current_install_index = 0
        self.install_next_file()

    def install_next_file(self):
        """Instaliraj sledeći fajl u redu."""
        if self.current_install_index >= len(self.files_to_install):
            self["status"].setText("All installations complete!")
            self.selected_files.clear()
            self.load_files()
            self["menu"].setList(self.file_display_list)
            self.update_status()
            return

        current_file = self.files_to_install[self.current_install_index]
        self["status"].setText(f"Installing {current_file} ({self.current_install_index + 1}/{len(self.files_to_install)})...")
        logging.debug(f"Processing file: {current_file}")

        file_path = os.path.join("/tmp", current_file)
        if not os.path.exists(file_path):
            logging.error(f"File {file_path} not found")
            self["status"].setText(f"File {current_file} not found!")
            self.current_install_index += 1
            self.install_next_file()
            return

        if current_file.endswith(".ipk"):
            self.current_package_name = None
            package_name = self.get_ipk_package_name(file_path)
            if package_name:
                self.current_package_name = package_name
            else:
                package_name = re.sub(r'[_-]\d+\.\d+\.\d+.*', '', current_file).replace('.ipk', '')
                self.current_package_name = package_name
                logging.warning(f"Using fallback package name: {package_name} for {current_file}")
            install_command = f"opkg install {file_path}"
            self.container.execute(install_command)
        elif current_file.endswith(".tar.gz"):
            self.install_tar_gz_file(file_path, current_file)
        elif current_file.endswith(".sh"):
            os.chmod(file_path, 0o755)
            install_command = f"bash {file_path}"
            self.container.execute(install_command)
        else:
            logging.error(f"Unsupported file type: {current_file}")
            self["status"].setText(f"Unsupported file type: {current_file}")
            self.current_install_index += 1
            self.install_next_file()

    def get_ipk_package_name(self, ipk_path):
        """Izvuci naziv paketa iz IPK fajla (preuzeto iz originalnog koda)."""
        try:
            temp_dir = "/tmp/ipk_extract/"
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            os.makedirs(temp_dir)

            with tarfile.open(ipk_path, "r:*") as tar:
                tar.extractall(path=temp_dir)

            control_tar = None
            for root, _, files in os.walk(temp_dir):
                for f in files:
                    if f == "control.tar.gz":
                        control_tar = os.path.join(root, f)
                        break
                if control_tar:
                    break

            if not control_tar:
                logging.warning(f"No control.tar.gz found in {ipk_path}")
                return None

            with tarfile.open(control_tar, "r:gz") as control:
                control.extractall(path=temp_dir)

            control_file = os.path.join(temp_dir, "control")
            if not os.path.exists(control_file):
                logging.warning(f"No control file found in {ipk_path}")
                shutil.rmtree(temp_dir)
                return None

            package_name = None
            with open(control_file, "r") as f:
                for line in f:
                    if line.startswith("Package:"):
                        package_name = line.split(":", 1)[1].strip()
                        break

            shutil.rmtree(temp_dir)

            if package_name:
                if package_name.startswith("enigma2-plugin-extensions-"):
                    package_name = package_name.replace("enigma2-plugin-extensions-", "")
                logging.debug(f"Extracted package name: {package_name} from {ipk_path}")
                return package_name
            else:
                logging.warning(f"No Package field found in control file for {ipk_path}")
                return None

        except Exception as e:
            logging.error(f"Error extracting package name from {ipk_path}: {str(e)}")
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            return None

    def install_tar_gz_file(self, tar_gz_path, tar_gz_file):
        """Instaliraj TAR.GZ fajl (prilagođeno iz originalnog koda)."""
        logging.debug(f"Extracting TAR.GZ file: {tar_gz_path}")
        try:
            if os.path.exists(TEMP_EXTRACT_DIR):
                shutil.rmtree(TEMP_EXTRACT_DIR)
            os.makedirs(TEMP_EXTRACT_DIR)

            with tarfile.open(tar_gz_path, "r:gz") as tar:
                tar.extractall(path=TEMP_EXTRACT_DIR)

            extensions_path = os.path.join(TEMP_EXTRACT_DIR, "usr", "lib", "enigma2", "python", "Plugins", "Extensions")
            if os.path.exists(extensions_path):
                plugin_name = None
                for item in os.listdir(extensions_path):
                    if os.path.isdir(os.path.join(extensions_path, item)):
                        plugin_name = item
                        break

                if plugin_name:
                    dest_path = os.path.join(EXTENSIONS_DIR, plugin_name)
                    if os.path.exists(dest_path):
                        shutil.rmtree(dest_path)
                    shutil.copytree(os.path.join(extensions_path, plugin_name), dest_path)
                    logging.debug(f"Copied plugin {plugin_name} to {dest_path}")
                    self.log_installed_plugin(plugin_name)
                    self["status"].setText(f"{tar_gz_file} installed successfully!")
                    self.session.open(MessageBox, f"The TAR.GZ {tar_gz_file} has been installed. Please restart Enigma manually.", MessageBox.TYPE_INFO, timeout=10)
                    shutil.rmtree(TEMP_EXTRACT_DIR)
                    self.current_install_index += 1
                    self.install_next_file()
                else:
                    self["status"].setText(f"No plugin directory found in {tar_gz_file}!")
                    logging.error(f"No plugin directory found in {extensions_path}")
                    shutil.rmtree(TEMP_EXTRACT_DIR)
                    self.current_install_index += 1
                    self.install_next_file()
            else:
                logging.warning(f"No Extensions directory found in {tar_gz_file}, using tar xzvf -C /")
                self.container.execute(f"tar xzvf {tar_gz_path} -C /")
                shutil.rmtree(TEMP_EXTRACT_DIR)

        except Exception as e:
            self["status"].setText(f"Error installing {tar_gz_file}: {str(e)}")
            logging.error(f"Error installing TAR.GZ {tar_gz_file}: {str(e)}")
            if os.path.exists(TEMP_EXTRACT_DIR):
                shutil.rmtree(TEMP_EXTRACT_DIR)
            self.current_install_index += 1
            self.install_next_file()

    def log_installed_plugin(self, plugin_name):
        """Log an installed plugin to the file (preuzeto iz originalnog koda)."""
        try:
            plugin_dir = os.path.dirname(INSTALLED_PLUGINS_FILE)
            if not os.path.exists(plugin_dir):
                os.makedirs(plugin_dir)
                logging.debug(f"Created directory: {plugin_dir}")

            existing_plugins = set()
            if os.path.exists(INSTALLED_PLUGINS_FILE):
                with open(INSTALLED_PLUGINS_FILE, "r") as f:
                    existing_plugins = {line.strip() for line in f if line.strip()}

            if plugin_name not in existing_plugins:
                with open(INSTALLED_PLUGINS_FILE, "a") as f:
                    f.write(f"{plugin_name}\n")
                logging.debug(f"Logged plugin {plugin_name} to {INSTALLED_PLUGINS_FILE}")
        except Exception as e:
            logging.error(f"Error logging plugin {plugin_name}: {str(e)}")
            self["status"].setText(f"Error logging plugin {plugin_name}: {str(e)}")

    def install_finished(self, retval):
        """Handle completion of IPK, TAR.GZ or SH installation."""
        if self.current_install_index >= len(self.files_to_install):
            return

        current_file = self.files_to_install[self.current_install_index]
        if current_file.endswith(".ipk"):
            if retval == 0:
                logging.debug(f"Successfully installed IPK: {current_file}")
                self["status"].setText(f"{current_file} installed successfully!")
                if hasattr(self, 'current_package_name') and self.current_package_name:
                    self.log_installed_plugin(self.current_package_name)
                self.session.open(MessageBox, f"The IPK {current_file} has been installed. Please restart Enigma manually.", MessageBox.TYPE_INFO, timeout=10)
            else:
                logging.error(f"Error installing IPK {current_file}, retval: {retval}")
                self["status"].setText(f"Error installing {current_file}! Check logs.")
            self.current_install_index += 1
            self.install_next_file()
        elif current_file.endswith(".tar.gz"):
            pass
        elif current_file.endswith(".sh"):
            if retval == 0:
                logging.debug(f"Successfully executed SH file: {current_file}")
                self["status"].setText(f"{current_file} executed successfully!")
                self.session.open(MessageBox, f"The SH file {current_file} has been executed. Please restart Enigma manually if required.", MessageBox.TYPE_INFO, timeout=10)
            else:
                logging.error(f"Error executing SH file {current_file}, retval: {retval}")
                self["status"].setText(f"Error executing {current_file}! Check logs.")
            self.current_install_index += 1
            self.install_next_file()

        self.load_files()
        self["menu"].setList(self.file_display_list)

    def restart_enigma2(self):
        """Restart Enigma2."""
        self.container.execute("init 4 && init 3")
        self.close()

class CiefpsettingsPanel(Screen):
    skin = """
    <screen name="CiefpsettingsPanel" position="center,center" size="1920,1080" backgroundColor="#011a2e">
        <widget name="separator0" position="0,10" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />  
        <!-- NASLOV -->
        <widget name="channel_title" position="0,20" size="1920,60" font="Bold;42" 
            halign="center" valign="center" backgroundColor="#012e01" foregroundColor="#FFFFFF" 
            transparent="0" zPosition="2" />
        <widget name="separator1" position="0,90" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />    
        <widget name="menu" position="20,100" size="950,800" scrollbarMode="showOnDemand" itemHeight="40" font="Regular;30" backgroundColor="#011a2e"/>
        <widget name="background" position="1000,100" size="900,800" pixmap="/usr/lib/enigma2/python/Plugins/Extensions/CiefpsettingsPanel/settingspanel.png" zPosition="-1" alphatest="on" />
        <widget name="separator2" position="0,900" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />
        <widget name="status" position="20,910" size="900,40" transparent="1" font="Regular;24" halign="center" foregroundColor="#03ff0b" backgroundColor="#011a2e"/>
        <widget name="progress_text" position="950,910" size="900,40" font="Regular;24" halign="center" foregroundColor="#03ff0b" backgroundColor="#011a2e"/>
        <widget name="progress_bar" position="20,950" size="1880,30" backgroundColor="#333333" foregroundColor="#1F771F" borderWidth="1" />
        <widget name="separator3" position="0,990" size="1920,3" backgroundColor="#d5fa02" zPosition="1" />
        <widget name="key_red" position="20,1000" size="460,50" font="Bold;24" halign="center" backgroundColor="#9F1313" foregroundColor="#000000" />
        <widget name="key_green" position="490,1000" size="460,50" font="Bold;24" halign="center" backgroundColor="#1F771F" foregroundColor="#000000" />
        <widget name="key_yellow" position="960,1000" size="460,50" font="Bold;24" halign="center" backgroundColor="#9F9F13" foregroundColor="#000000" />
        <widget name="key_blue" position="1430,1000" size="460,50" font="Bold;24" halign="center" backgroundColor="#13389F" foregroundColor="#000000" />
    </screen>
    """
    
    def __init__(self, session):
        self.session = session
        Screen.__init__(self, session)

        self["channel_title"] = Label(f"..:: Ciefpsettings Panel ::.. (Version {PLUGIN_VERSION})")
        self.selected_plugins = set()
        self.plugin_display_list = [f"[ ] {plugin}" for plugin in PLUGINS.keys()]
        self.current_install_index = 0
        self.installed_plugins = set()
        self.failed_plugins = set()
        self.start_time = None
        self.pending_plugin = None
        self.pending_retval = None
        self.version_check_in_progress = False
        self.version_buffer = b''

        self["menu"] = MenuList(self.plugin_display_list)
        self["background"] = Pixmap()
        self["status"] = Label("Select plugins with OK, install with Green")
        self["key_red"] = Button("Plugin Manager")
        self["key_green"] = Button("Install Selected")
        self["key_blue"] = Button("Restart Enigma2")
        self["key_yellow"] = Button("IPK/TAR.GZ/SH Installer")

        self["progress_bar"] = ProgressBar()
        self["progress_text"] = Label("")

        # Separatori
        self["separator0"] = Label()
        self["separator1"] = Label()
        self["separator2"] = Label()
        self["separator3"] = Label()

        self["actions"] = ActionMap(
            ["ColorActions", "SetupActions"],
            {
                "red": self.open_plugin_manager,
                "green": self.start_installation,
                "ok": self.toggle_selection,
                "blue": self.restart_enigma2,
                "yellow": self.open_ipk_installer,
                "cancel": self.close,
            },
        )

        self.container = eConsoleAppContainer()
        self.container.appClosed.append(self.command_finished)
        self.update_status()

        # Automatska provera verzije pri pokretanju
        self.check_version_timer = eTimer()
        self.check_version_timer.callback.append(self.check_for_updates)
        self.check_version_timer.start(1000, True)

    def toggle_selection(self):
        """Toggle selection of the current plugin and log it immediately."""
        current_index = self["menu"].getSelectionIndex()
        current_plugin = list(PLUGINS.keys())[current_index]

        if current_plugin in self.selected_plugins:
            self.selected_plugins.remove(current_plugin)
            self.plugin_display_list[current_index] = f"[ ] {current_plugin}"
            self.remove_plugin_from_file(current_plugin)
        else:
            self.selected_plugins.add(current_plugin)
            self.plugin_display_list[current_index] = f"[X] {current_plugin}"
            self.log_selected_plugin(current_plugin)

        self["menu"].setList(self.plugin_display_list)
        self.update_status()

    def update_status(self):
        """Update status bar with number of selected items."""
        count = len(self.selected_plugins)
        if count == 0:
            self["status"].setText("Select plugins with OK, install with Green")
        elif count == 1:
            self["status"].setText("1 item selected")
        else:
            self["status"].setText(f"{count} items selected")

    def log_selected_plugin(self, plugin):
        """Log a single selected plugin to the file, avoiding duplicates."""
        try:
            logging.debug(f"Logging selected plugin: {plugin}")
            plugin_dir = os.path.dirname(INSTALLED_PLUGINS_FILE)
            if not os.path.exists(plugin_dir):
                os.makedirs(plugin_dir)
                logging.debug(f"Created directory: {plugin_dir}")

            existing_plugins = set()
            if os.path.exists(INSTALLED_PLUGINS_FILE):
                with open(INSTALLED_PLUGINS_FILE, "r") as f:
                    existing_plugins = {line.strip() for line in f if line.strip()}
                logging.debug(f"Existing plugins in file: {existing_plugins}")

            if plugin not in existing_plugins:
                with open(INSTALLED_PLUGINS_FILE, "a") as f:
                    f.write(f"{plugin}\n")
                logging.debug(f"Successfully logged plugin {plugin} to {INSTALLED_PLUGINS_FILE}")
            else:
                logging.debug(f"Plugin {plugin} already exists in {INSTALLED_PLUGINS_FILE}")

        except Exception as e:
            logging.error(f"Error logging plugin {plugin} to {INSTALLED_PLUGINS_FILE}: {str(e)}")
            self["status"].setText(f"Error logging plugin {plugin}: {str(e)}")

    def remove_plugin_from_file(self, plugin):
        """Uklanja plugin iz txt fajla ako je deselektovan ili instalacija nije uspela."""
        try:
            if os.path.exists(INSTALLED_PLUGINS_FILE):
                with open(INSTALLED_PLUGINS_FILE, "r") as f:
                    plugins = [line.strip() for line in f if line.strip()]
                plugins = [p for p in plugins if p != plugin]
                with open(INSTALLED_PLUGINS_FILE, "w") as f:
                    for p in plugins:
                        f.write(f"{p}\n")
                logging.debug(f"Removed plugin {plugin} from {INSTALLED_PLUGINS_FILE}")
        except Exception as e:
            logging.error(f"Error removing plugin {plugin} from {INSTALLED_PLUGINS_FILE}: {str(e)}")
            self["status"].setText(f"Error removing plugin {plugin}: {str(e)}")

    def find_plugin_folder(self, plugin_name):
        """Pronalazi folder plugina u Extensions direktorijumu, uzimajući u obzir sličnosti."""
        if not os.path.exists(EXTENSIONS_DIR):
            return None

        PLUGIN_FOLDER_MAP = {
            "Levi45 Addons Manager": "Levi45Addons",
            "TV Addon": "tvaddon",
            "SubsSupport 1.7.0-r18 Mnasr": "SubsSupport",
        }
        if plugin_name in PLUGIN_FOLDER_MAP:
            folder = PLUGIN_FOLDER_MAP[plugin_name]
            if os.path.exists(os.path.join(EXTENSIONS_DIR, folder)):
                return folder

        normalized_name = re.sub(r'[\s\-\_]', '', plugin_name.lower())
        normalized_name = re.sub(r'\d+\.\d+\.\d+.*|r\d+', '', normalized_name)
        for folder in os.listdir(EXTENSIONS_DIR):
            normalized_folder = re.sub(r'[\s\-\_]', '', folder.lower())
            if normalized_folder == normalized_name or folder.lower() == plugin_name.lower():
                return folder
        return None

    def start_installation(self):
        """Start installing selected plugins one by one."""
        if not self.selected_plugins:
            self["status"].setText("No plugins selected!")
            return

        self.start_time = time.time()

        self.plugins_to_install = list(self.selected_plugins)
        self.current_install_index = 0
        self.installed_plugins.clear()
        self.failed_plugins.clear()

        self["progress_bar"].setValue(0)
        self["progress_text"].setText(f"0/{len(self.plugins_to_install)} (0%)")

        self.install_next_plugin()

    def update_progress(self):
        """Ažuriraj progress bar tokom instalacije"""
        total = len(self.plugins_to_install)
        current = self.current_install_index
        if total > 0:
            percent = int((current / total) * 100)
            self["progress_bar"].setValue(percent)
            self["progress_text"].setText(f"{current}/{total} ({percent}%)")
            
    def install_next_plugin(self):
        """Install the next plugin in the queue."""
        logging.debug(f"Installing plugin {self.current_install_index + 1}/{len(self.plugins_to_install)}")

        self.update_progress()

        if self.current_install_index >= len(self.plugins_to_install):
            self["status"].setText("All installations complete!")
            logging.debug(f"All installations complete, installed_plugins: {self.installed_plugins}")
            self.show_installation_summary()
            return

        if hasattr(self, 'container') and self.container:
            try:
                self.container = None
            except:
                pass

        plugin = self.plugins_to_install[self.current_install_index]
        is_last = (self.current_install_index == len(self.plugins_to_install) - 1)

        self["status"].setText(
            f"Installing {plugin} ({self.current_install_index + 1}/{len(self.plugins_to_install)})...")
        logging.debug(f"Executing command for plugin: {plugin}")

        install_script = self.create_temp_install_script(plugin, is_last)

        if not os.path.exists(install_script):
            logging.error(f"Install script not created: {install_script}")
            self["status"].setText(f"Error: Could not create install script for {plugin}")
            self.current_install_index += 1
            self.install_timer = eTimer()
            self.install_timer.callback.append(self.install_next_plugin)
            self.install_timer.start(3000, True)
            return

        self.container = eConsoleAppContainer()
        self.container.appClosed.append(self.command_finished)

        logging.debug(f"Executing: bash {install_script}")
        self.container.execute(f"bash {install_script}")

    def show_installation_summary(self):
        """Prikaži summary instalacije sa vremenom trajanja"""
        elapsed = 0
        if self.start_time:
            elapsed = int(time.time() - self.start_time)
        minutes = elapsed // 60
        seconds = elapsed % 60

        summary = f"Installation completed in {minutes}:{seconds:02d}!\n\n"
        summary += f"✓ Successfully installed: {len(self.installed_plugins)}/{len(self.plugins_to_install)}\n"

        if self.failed_plugins:
            summary += f"✗ Failed: {len(self.failed_plugins)}\n\n"
            summary += "Failed plugins:\n"
            for plugin in self.failed_plugins:
                summary += f"  • {plugin}\n"

        if self.installed_plugins:
            summary += f"\n✓ Installed plugins ({len(self.installed_plugins)}):\n"
            plugins_list = list(self.installed_plugins)[:10]
            for plugin in plugins_list:
                summary += f"  • {plugin}\n"
            if len(self.installed_plugins) > 10:
                summary += f"  ... and {len(self.installed_plugins) - 10} more\n"

        self.log_installation_summary()

        if self.installed_plugins:
            self.session.openWithCallback(
                self.final_restart,
                MessageBox,
                summary,
                MessageBox.TYPE_INFO,
                timeout=15
            )
        else:
            self.session.open(MessageBox, summary, MessageBox.TYPE_INFO, timeout=10)
            self.clear_selections()

    def log_installation_summary(self):
        """Loguj summary instalacije u fajl"""
        log_file = "/tmp/ciefp_install_summary.txt"
        try:
            with open(log_file, 'w') as f:
                f.write("=== CiefpSettingsPanel Installation Summary ===\n")
                f.write(f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total plugins: {len(self.plugins_to_install)}\n")
                f.write(f"Successfully installed: {len(self.installed_plugins)}\n")
                f.write(f"Failed: {len(self.failed_plugins)}\n\n")

                if self.installed_plugins:
                    f.write("✓ SUCCESSFUL:\n")
                    for p in sorted(self.installed_plugins):
                        f.write(f"  • {p}\n")

                if self.failed_plugins:
                    f.write("\n✗ FAILED:\n")
                    for p in sorted(self.failed_plugins):
                        f.write(f"  • {p}\n")

            logging.info(f"Installation summary saved to {log_file}")
        except Exception as e:
            logging.error(f"Error saving summary: {e}")

    def command_finished(self, retval):
        """Handle completion of a plugin installation."""
        import datetime

        if self.current_install_index >= len(self.plugins_to_install):
            return

        current_plugin = self.plugins_to_install[self.current_install_index]
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        logging.debug(f"[{current_time}] Installation finished for plugin {current_plugin}, return value: {retval}")

        self.pending_plugin = current_plugin
        self.pending_retval = retval

        self.check_timer = eTimer()
        self.check_timer.callback.append(self.check_installation)
        self.check_timer.start(3000, True)

    def check_installation(self):
        """Proveri instalaciju nakon odloženog vremena (asinhrono)."""
        current_plugin = self.pending_plugin
        retval = self.pending_retval

        folder_name = self.find_plugin_folder(current_plugin)
        package_installed = False

        if folder_name:
            plugin_folder = os.path.join(EXTENSIONS_DIR, folder_name)
            if os.path.exists(plugin_folder):
                package_installed = True
                logging.debug(f"✓ Plugin folder exists: {plugin_folder}")
            else:
                logging.debug(f"✗ Plugin folder does NOT exist: {plugin_folder}")

        if retval == 0 and package_installed:
            logging.debug(f"✓ Plugin {current_plugin} successfully installed")
            self.installed_plugins.add(current_plugin)
            self.current_install_index += 1
            self.install_timer = eTimer()
            self.install_timer.callback.append(self.install_next_plugin)
            self.install_timer.start(2000, True)
        else:
            logging.warning(f"✗ Plugin {current_plugin} not installed properly, retval: {retval}")
            self.failed_plugins.add(current_plugin)
            self.handle_failed_plugin(current_plugin, retval, folder_name, package_installed)

    def handle_failed_plugin(self, current_plugin, retval, folder_name, package_installed):
        """Obradi neuspeli plugin sa opcijama"""
        error_details = []
        if retval != 0:
            error_details.append(f"Return code: {retval}")
        if not folder_name:
            error_details.append("Folder name not found")
        if not package_installed:
            error_details.append("Plugin folder does not exist")

        error_msg = f"Plugin {current_plugin} failed to install!\n\n"
        error_msg += "\n".join(error_details)
        error_msg += "\n\nWhat do you want to do?"

        def callback(choice):
            if choice == "skip":
                self.current_install_index += 1
                self.install_timer = eTimer()
                self.install_timer.callback.append(self.install_next_plugin)
                self.install_timer.start(2000, True)
            elif choice == "retry":
                self.install_timer = eTimer()
                self.install_timer.callback.append(self.install_next_plugin)
                self.install_timer.start(2000, True)
            elif choice == "stop":
                self.show_installation_summary()

        choices = [
            ("Skip this plugin and continue", "skip"),
            ("Retry installation", "retry"),
            ("Stop installation", "stop")
        ]

        self.session.openWithCallback(
            callback,
            ChoiceBox,
            title=f"Plugin {current_plugin} failed to install!",
            list=choices
        )

    def clear_selections(self):
        """Clear selections and reset display."""
        self.selected_plugins.clear()
        self.plugin_display_list = [f"[ ] {plugin}" for plugin in PLUGINS.keys()]
        self["menu"].setList(self.plugin_display_list)
        self.update_status()
        
    def create_temp_install_script(self, plugin, is_last):
        """Kreira privremenu skriptu za instalaciju sa SKIP_REBOOT varijablom."""
        script_path = f"/tmp/install_{plugin.replace(' ', '_').replace('/', '_')}.sh"
        
        original_command = PLUGINS[plugin]
        
        script_content = f'''#!/bin/sh
# Instalacija {plugin}
# Batch installation mode

echo "=== Starting installation of {plugin} ==="
date

if [ "{str(is_last).lower()}" = "true" ]; then
    export SKIP_REBOOT=0
    echo "Last plugin in queue - restart will be performed after installation"
else
    export SKIP_REBOOT=1
    echo "Skipping restart for {plugin} (batch installation)"
fi

echo "Running: {original_command}"
{original_command}

wait
sync
sleep 6

EXIT_CODE=$?
if [ $EXIT_CODE -eq 0 ]; then
    echo "Installation of {plugin} completed successfully (exit code: $EXIT_CODE)"
else
    echo "ERROR: Installation of {plugin} failed with exit code $EXIT_CODE"
fi

rm -f "$0"

echo "=== END OF INSTALLATION FOR {plugin} ==="
date

exit $EXIT_CODE
'''
        
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        os.chmod(script_path, 0o755)
        return script_path
        
    def final_restart(self, answer):
        """Konačni restart nakon svih instalacija."""
        if answer:
            self["status"].setText("Restarting Enigma2...")
            self.container.execute("init 4 && init 3")
            self.close()

    def open_plugin_manager(self):
        """Open the Plugin Manager screen."""
        self.session.open(CiefpPluginManager)

    def open_ipk_installer(self):
        """Open the IPK/TAR.GZ/SH Installer screen if files are available."""
        ipk_files = glob.glob("/tmp/*.ipk")
        tar_gz_files = glob.glob("/tmp/*.tar.gz")
        sh_files = glob.glob("/tmp/*.sh")
        if not (ipk_files or tar_gz_files or sh_files):
            self["status"].setText("There are no IPK, TAR.GZ or SH files available in /tmp")
            logging.debug("No IPK, TAR.GZ or SH files found in /tmp, skipping IPKInstaller screen")
            return
        self.session.open(IPKInstaller)

    def check_for_updates(self):
        """Provera dostupnih ažuriranja."""
        try:
            if self.version_check_in_progress:
                return
            self.version_check_in_progress = True
            self["status"].setText("Checking for updates...")
            self.version_buffer = b''
            self.container = eConsoleAppContainer()
            self.container.dataAvail.append(self.version_data_avail)
            self.container.appClosed.append(self.version_check_closed)
            self.container.execute(f"wget -q -O - {VERSION_URL}")
        except Exception as e:
            self.version_check_in_progress = False
            self["status"].setText(f"Update error: {str(e)}")
            logging.error(f"Error checking for updates: {str(e)}")

    def version_data_avail(self, data):
        """Sakupljanje podataka o verziji."""
        self.version_buffer += data

    def version_check_closed(self, retval):
        """Obrada rezultata provere verzije."""
        self.version_check_in_progress = False
        if retval == 0:
            try:
                remote_version = self.version_buffer.decode().strip()
                if remote_version != PLUGIN_VERSION:
                    self.session.openWithCallback(
                        self.start_update,
                        MessageBox,
                        f"Update available ({remote_version}). Install now?",
                        MessageBox.TYPE_YESNO
                    )
                else:
                    self["status"].setText("Plugin is up to date.")
            except Exception as e:
                self["status"].setText(f"Update check failed: {str(e)}")
                logging.error(f"Error decoding version data: {str(e)}")
        else:
            self["status"].setText("Update check failed.")
            logging.error(f"Version check failed with return value: {retval}")

    def start_update(self, answer):
        """Pokretanje ažuriranja ako je korisnik potvrdio."""
        if answer:
            try:
                self["status"].setText("Backing up installed plugins list...")
                if os.path.exists(INSTALLED_PLUGINS_FILE):
                    shutil.copy2(INSTALLED_PLUGINS_FILE, BACKUP_PLUGINS_FILE)
                    logging.debug(f"Backed up {INSTALLED_PLUGINS_FILE} to {BACKUP_PLUGINS_FILE}")
                else:
                    logging.debug(f"No {INSTALLED_PLUGINS_FILE} found for backup")

                self["status"].setText("Updating plugin...")
                self.container = eConsoleAppContainer()
                self.container.appClosed.append(self.update_completed)
                self.container.execute(UPDATE_COMMAND)
            except Exception as e:
                self["status"].setText(f"Backup error: {str(e)}")
                logging.error(f"Error during backup: {str(e)}")

    def update_completed(self, retval):
        """Obrada završetka ažuriranja."""
        try:
            if os.path.exists(BACKUP_PLUGINS_FILE):
                plugin_dir = os.path.dirname(INSTALLED_PLUGINS_FILE)
                if not os.path.exists(plugin_dir):
                    os.makedirs(plugin_dir)
                    logging.debug(f"Created directory: {plugin_dir}")

                shutil.move(BACKUP_PLUGINS_FILE, INSTALLED_PLUGINS_FILE)
                logging.debug(f"Restored {BACKUP_PLUGINS_FILE} to {INSTALLED_PLUGINS_FILE}")
            else:
                logging.debug(f"No backup file {BACKUP_PLUGINS_FILE} found for restoration")

            if retval == 0:
                self["status"].setText("Update successful. Restarting...")
                self.session.open(TryQuitMainloop, 3)
            else:
                self["status"].setText("Update failed.")
                logging.error(f"Update failed with return value: {retval}")
        except Exception as e:
            self["status"].setText(f"Restore error: {str(e)}")
            logging.error(f"Error during restore: {str(e)}")

    def restart_enigma2(self):
        """Restart Enigma2."""
        self.container.execute("init 4 && init 3")
        self.close()

def Plugins(**kwargs):
    return [
        PluginDescriptor(
            name="Ciefpsettings Panel",
            description=f"Manage and install plugins (Version {PLUGIN_VERSION})",
            where=PluginDescriptor.WHERE_PLUGINMENU,
            icon="icon.png",
            fnc=lambda session, **kwargs: session.open(CiefpsettingsPanel),
        )
    ]