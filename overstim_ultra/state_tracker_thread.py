import json
import logging
import os
import time
from configparser import ConfigParser

from PySide6.QtCore import QThread
from buttplug import Client, ProtocolSpec

from owstate import OverwatchStateTracker
from vibe import VibeManager


def resource_path(relative_path):
    return os.path.join(os.path.abspath("."), relative_path)


def clamp_value(value, max_value, min_value=0, value_name="value"):
    if value > max_value:
        value = max_value
    elif value < min_value:
        print(f"Tried to set {value_name} to {value} but it cannot be lower than {min_value}. Setting it to {min_value}.")
        value = min_value
    return value


def round_value_to_nearest_step(value, step):
    digits_to_round_to = len(str(float(step)).split(".")[1])
    return round(step * round(value / step, 0), digits_to_round_to)


def get_devices():
    return [device for device in client.devices.values() if device.name not in EXCLUDED_DEVICE_NAMES]


def update_device_count(last_device_count):
    current_device_count = len(get_devices())
    if current_device_count != last_device_count:
        window["-DEVICE_COUNT-"].update(current_device_count)
        return current_device_count


class OverwatchStateTracker2(QThread):
    def __init__(self,
            config: ConfigParser,
    ) -> None:
        super().__init__()
        self.config = config

        self.shutdown_flag = False
        self.ost = OverwatchStateTracker()
        self.client = Client("OverStim", ProtocolSpec.v3)
        self.vibe_manager = VibeManager()

    def run(self) -> None:
        config = self.config
        client = self.client
        vibe_manager = self.vibe_manager

        # Define global constants
        try:
            BEEP_ENABLED = config["OverStim"].getboolean("BEEP_ENABLED")
            USING_INTIFACE = config["OverStim"].getboolean("USING_INTIFACE")
            MAX_VIBE_INTENSITY = clamp_value(config["OverStim"].getfloat("MAX_VIBE_INTENSITY"), 1,
                                             value_name="MAX_VIBE_INTENSITY")
            SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY = config["OverStim"].getboolean(
                "SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY")
            EXCLUDED_DEVICE_NAMES = json.loads(config["OverStim"].get("EXCLUDED_DEVICE_NAMES"))
        except Exception as err:
            logging.critical(str(err))
            return

        # Define constants
        try:
            VIBE_FOR_ELIM = config["OverStim"].getboolean("VIBE_FOR_ELIM")
            ELIM_VIBE_INTENSITY = config["OverStim"].getfloat("ELIM_VIBE_INTENSITY")
            ELIM_VIBE_DURATION = config["OverStim"].getfloat("ELIM_VIBE_DURATION")
            VIBE_FOR_ASSIST = config["OverStim"].getboolean("VIBE_FOR_ASSIST")
            ASSIST_VIBE_INTENSITY = config["OverStim"].getfloat("ASSIST_VIBE_INTENSITY")
            ASSIST_VIBE_DURATION = config["OverStim"].getfloat("ASSIST_VIBE_DURATION")
            VIBE_FOR_SAVE = config["OverStim"].getboolean("VIBE_FOR_SAVE")
            SAVE_VIBE_INTENSITY = config["OverStim"].getfloat("SAVE_VIBE_INTENSITY")
            SAVE_VIBE_DURATION = config["OverStim"].getfloat("SAVE_VIBE_DURATION")
            VIBE_FOR_BEING_BEAMED = config["OverStim"].getboolean("VIBE_FOR_BEING_BEAMED")
            VIBE_FOR_BEING_ORBED = config["OverStim"].getboolean("VIBE_FOR_BEING_ORBED")
            HACKED_EVENT = config["OverStim"].getint("HACKED_EVENT")
            HACKED_PATTERN = json.loads(config["OverStim"].get("HACKED_PATTERN"))
            BEING_BEAMED_VIBE_INTENSITY = config["OverStim"].getfloat("BEING_BEAMED_VIBE_INTENSITY")
            BEING_ORBED_VIBE_INTENSITY = config["OverStim"].getfloat("BEING_ORBED_VIBE_INTENSITY")

            # Juno-specific constants
            JUNO_VIBE_FOR_GLIDE_BOOST = config["OverStim"].getboolean("JUNO_VIBE_FOR_GLIDE_BOOST")
            JUNO_GLIDE_BOOST_PATTERN = json.loads(config["OverStim"].get("JUNO_GLIDE_BOOST_PATTERN"))
            JUNO_VIBE_FOR_PULSAR_TORPEDOES = config["OverStim"].getboolean("JUNO_VIBE_FOR_PULSAR_TORPEDOES")
            JUNO_PULSAR_TORPEDOES_PATTERN = json.loads(config["OverStim"].get("JUNO_PULSAR_TORPEDOES_PATTERN"))
            JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY = config["OverStim"].getfloat(
                "JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY")

            # Lucio-specific constants
            LUCIO_VIBE_FOR_HEALING_SONG = config["OverStim"].getboolean("LUCIO_VIBE_FOR_HEALING_SONG")
            LUCIO_HEALING_SONG_PATTERN = json.loads(config["OverStim"].get("LUCIO_HEALING_SONG_PATTERN"))
            LUCIO_VIBE_FOR_SPEED_SONG = config["OverStim"].getboolean("LUCIO_VIBE_FOR_SPEED_SONG")
            LUCIO_SPEED_SONG_PATTERN = json.loads(config["OverStim"].get("LUCIO_SPEED_SONG_PATTERN"))

            # Mercy-specific constants
            MERCY_VIBE_FOR_RESURRECT = config["OverStim"].getboolean("MERCY_VIBE_FOR_RESURRECT")
            MERCY_RESURRECT_VIBE_INTENSITY = config["OverStim"].getfloat("MERCY_RESURRECT_VIBE_INTENSITY")
            MERCY_RESURRECT_VIBE_DURATION = config["OverStim"].getfloat("MERCY_RESURRECT_VIBE_DURATION")
            MERCY_VIBE_FOR_HEAL_BEAM = config["OverStim"].getboolean("MERCY_VIBE_FOR_HEAL_BEAM")
            MERCY_HEAL_BEAM_VIBE_INTENSITY = config["OverStim"].getfloat("MERCY_HEAL_BEAM_VIBE_INTENSITY")
            MERCY_VIBE_FOR_DAMAGE_BEAM = config["OverStim"].getboolean("MERCY_VIBE_FOR_DAMAGE_BEAM")
            MERCY_DAMAGE_BEAM_VIBE_INTENSITY = config["OverStim"].getfloat("MERCY_DAMAGE_BEAM_VIBE_INTENSITY")

            # Zen-specific constants
            ZEN_VIBE_FOR_HARMONY_ORB = config["OverStim"].getboolean("ZEN_VIBE_FOR_HARMONY_ORB")
            ZEN_HARMONY_ORB_VIBE_INTENSITY = config["OverStim"].getfloat("ZEN_HARMONY_ORB_VIBE_INTENSITY")
            ZEN_VIBE_FOR_DISCORD_ORB = config["OverStim"].getboolean("ZEN_VIBE_FOR_DISCORD_ORB")
            ZEN_DISCORD_ORB_VIBE_INTENSITY = config["OverStim"].getfloat("ZEN_DISCORD_ORB_VIBE_INTENSITY")

            # Other constants
            MAX_REFRESH_RATE = config["OverStim"].getint("MAX_REFRESH_RATE")
            DEAD_REFRESH_RATE = config["OverStim"].getfloat("DEAD_REFRESH_RATE")
            LUCIO_CROSSFADE_BUFFER = config["OverStim"].getint("LUCIO_CROSSFADE_BUFFER")
            MERCY_BEAM_DISCONNECT_BUFFER = config["OverStim"].getint("MERCY_BEAM_DISCONNECT_BUFFER")
            ZEN_ORB_DISCONNECT_BUFFER = config["OverStim"].getint("ZEN_ORB_DISCONNECT_BUFFER")
        except Exception as config_error:
            logging.critical(str(config_error))
            return

        while not self.shutdown_flag:
            logging.debug('dummy')
            time.sleep(3)
        return

        # Initialize variables
        if window["-PROGRAM_STATUS-"].get() != "INTIFACE ERROR":
            player = OverwatchStateTracker()
            player.supported_heroes["Lucio"].crossfade_buffer_size = LUCIO_CROSSFADE_BUFFER
            player.supported_heroes["Mercy"].beam_disconnect_buffer_size = MERCY_BEAM_DISCONNECT_BUFFER
            player.supported_heroes["Zenyatta"].orb_disconnect_buffer_size = ZEN_ORB_DISCONNECT_BUFFER
        last_refresh = 0
        device_count = 0

        while True:

            if USING_INTIFACE and not client.connected:
                if window["-PROGRAM_STATUS-"].get() != "INTIFACE ERROR":
                    window["Start"].update(disabled=True)
                    window["-PROGRAM_STATUS-"].update("INTIFACE ERROR")
                    print(
                        "Lost connection to Intiface. Make sure Intiface Central is started and then restart OverStim.")
                event, values = window.read()
                if event == sg.WIN_CLOSED or event == "Quit":
                    window.close()
                    print("Window closed.")
                    break

            device_count = update_device_count(device_count)

            event, values = window.read(timeout=10)
            if event == sg.WIN_CLOSED or event == "Quit":
                window.close()
                print("Window closed.")
                break

            elif event == "-HERO_SELECTOR-":
                hero_selected = values["-HERO_SELECTOR-"]
                player.switch_hero(hero_selected)
                print(f"Hero switched to {hero_selected}.")

            elif event == "-HERO_AUTO_DETECT-":
                checkbox_state = values["-HERO_AUTO_DETECT-"]
                player.hero_auto_detect = checkbox_state
                window["-HERO_SELECTOR-"].update(disabled=checkbox_state)

            elif event == "Start":
                window["Stop"].update(disabled=False)
                window["Start"].update(disabled=True)
                window["-PROGRAM_STATUS-"].update("RUNNING")
                print("Running...")
                vibe_manager.stopped = False

                player.start_tracking(MAX_REFRESH_RATE)

                counter = 0
                start_time = time.time()

                while True:

                    if USING_INTIFACE and not client.connected:
                        break  # TODO: Is this all that needs to be done?

                    counter += 1
                    device_count = update_device_count(device_count)
                    current_time = time.time()
                    await vibe_manager.update(current_time)

                    event, values = window.read(timeout=1)
                    if vibe_manager.stopped:
                        print("Emergency stop detected.")
                        event = "Stop"
                    if event == sg.WIN_CLOSED or event == "Quit":
                        window.close()
                        break
                    elif event == "Stop":
                        await vibe_manager.stop_all_devices()
                        window["-PROGRAM_STATUS-"].update("STOPPING")
                        window["Stop"].update(disabled=True)
                        window["Quit"].update(disabled=True)
                        print("Stopped.")
                        window.refresh()
                        break
                    elif event == "-HERO_SELECTOR-":
                        hero_selected = values["-HERO_SELECTOR-"]
                        player.switch_hero(hero_selected)
                        print(f"Hero switched to {hero_selected}.")
                    elif event == "-HERO_AUTO_DETECT-":
                        checkbox_state = values["-HERO_AUTO_DETECT-"]
                        player.hero_auto_detect = checkbox_state
                        window["-HERO_SELECTOR-"].update(disabled=checkbox_state)

                    if (not player.is_dead) or (
                            player.is_dead and current_time >= last_refresh + (1 / float(DEAD_REFRESH_RATE))):
                        last_refresh = current_time
                        player.refresh()

                        vibe_exists_for_being_hacked = vibe_manager.vibe_exists_for_trigger("hacked")
                        if HACKED_EVENT != 0:
                            if player.hacked and not vibe_exists_for_being_hacked:
                                if HACKED_EVENT == 1:
                                    vibe_manager.clear_vibes()
                                    vibe_manager.add_permanent_vibe(0, "hacked")
                                elif HACKED_EVENT == 2:
                                    vibe_manager.clear_vibes()
                                    vibe_manager.add_permanent_pattern(HACKED_PATTERN, "hacked")
                            elif not player.hacked and vibe_exists_for_being_hacked:
                                vibe_manager.remove_pattern_by_trigger("hacked")

                        if not vibe_exists_for_being_hacked:
                            if VIBE_FOR_ELIM:
                                new_elims = player.new_notifs.get("elimination", 0)
                                if new_elims > 0:
                                    vibe_manager.add_timed_vibe(new_elims * ELIM_VIBE_INTENSITY, "elimination",
                                                                ELIM_VIBE_DURATION)

                            if VIBE_FOR_ASSIST:
                                new_assists = player.new_notifs.get("assist", 0)
                                if new_assists > 0:
                                    vibe_manager.add_timed_vibe(new_assists * ASSIST_VIBE_INTENSITY, "assist",
                                                                ASSIST_VIBE_DURATION)

                            if VIBE_FOR_SAVE:
                                new_saves = player.new_notifs.get("save", 0)
                                if new_saves > 0 and (player.hero.name != "Mercy" or (
                                        player.hero.name == "Mercy" and not player.hero.resurrecting)):
                                    vibe_manager.add_timed_vibe(new_saves * SAVE_VIBE_INTENSITY, "save",
                                                                SAVE_VIBE_DURATION)

                            if VIBE_FOR_BEING_BEAMED:
                                vibe_manager.toggle_vibe_to_condition("being beamed", BEING_BEAMED_VIBE_INTENSITY,
                                                                      player.being_beamed)

                            if VIBE_FOR_BEING_ORBED:
                                vibe_manager.toggle_vibe_to_condition("being orbed", BEING_ORBED_VIBE_INTENSITY,
                                                                      player.being_orbed)

                            if player.hero.name == "Other":
                                pass

                            elif player.hero.name == "Juno":

                                if JUNO_VIBE_FOR_GLIDE_BOOST:
                                    vibe_manager.toggle_pattern_to_condition("juno glide boost",
                                                                             JUNO_GLIDE_BOOST_PATTERN,
                                                                             player.hero.glide_boost)

                                if JUNO_VIBE_FOR_PULSAR_TORPEDOES:
                                    vibe_manager.toggle_pattern_to_condition("juno pulsar torpedoes",
                                                                             JUNO_PULSAR_TORPEDOES_PATTERN,
                                                                             player.hero.pulsar_torpedoes and not player.hero.pulsar_torpedoes_firing)
                                    vibe_manager.toggle_vibe_to_condition("juno pulsar torpedoes firing",
                                                                          JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY,
                                                                          player.hero.pulsar_torpedoes_firing)

                            elif player.hero.name == "Lucio":

                                if LUCIO_VIBE_FOR_HEALING_SONG:
                                    vibe_manager.toggle_pattern_to_condition("lucio healing song",
                                                                             LUCIO_HEALING_SONG_PATTERN,
                                                                             player.hero.healing_song)

                                if LUCIO_VIBE_FOR_SPEED_SONG:
                                    vibe_manager.toggle_pattern_to_condition("lucio speed song",
                                                                             LUCIO_SPEED_SONG_PATTERN,
                                                                             player.hero.speed_song)

                            elif player.hero.name == "Mercy":

                                if MERCY_VIBE_FOR_RESURRECT:
                                    if player.hero.resurrecting and not vibe_manager.vibe_for_trigger_created_within_seconds(
                                            "mercy resurrect", 3):
                                        vibe_manager.add_timed_vibe(MERCY_RESURRECT_VIBE_INTENSITY, "mercy resurrect",
                                                                    MERCY_RESURRECT_VIBE_DURATION)

                                if MERCY_VIBE_FOR_HEAL_BEAM:
                                    vibe_manager.toggle_vibe_to_condition("mercy heal beam",
                                                                          MERCY_HEAL_BEAM_VIBE_INTENSITY,
                                                                          player.hero.heal_beam)

                                if MERCY_VIBE_FOR_DAMAGE_BEAM:
                                    vibe_manager.toggle_vibe_to_condition("mercy damage beam",
                                                                          MERCY_DAMAGE_BEAM_VIBE_INTENSITY,
                                                                          player.hero.damage_beam)

                            elif player.hero.name == "Zenyatta":

                                if ZEN_VIBE_FOR_HARMONY_ORB:
                                    vibe_manager.toggle_vibe_to_condition("zenyatta harmony orb",
                                                                          ZEN_HARMONY_ORB_VIBE_INTENSITY,
                                                                          player.hero.harmony_orb)

                                if ZEN_VIBE_FOR_DISCORD_ORB:
                                    vibe_manager.toggle_vibe_to_condition("zenyatta discord orb",
                                                                          ZEN_DISCORD_ORB_VIBE_INTENSITY,
                                                                          player.hero.discord_orb)

                        if player.hero_auto_detect and player.detected_hero != player.hero.name:
                            print(f"Hero switch detected: {player.detected_hero}")
                            window["-HERO_SELECTOR-"].update(player.detected_hero)
                            vibe_manager.clear_vibes_matching_regex(f"^{player.hero.name.lower()}")
                            player.switch_hero(player.detected_hero)

                if event == sg.WIN_CLOSED or event == "Quit":
                    print("Window closed.")
                    break

                duration = time.time() - start_time
                print(
                    f"Loops: {counter} | Loops per second: {round(counter / duration, 2)} | Avg. time: {round(1000 * (duration / counter), 2)}ms")
                window.refresh()

                player.stop_tracking()

                window["-PROGRAM_STATUS-"].update("READY")
                window["Quit"].update(disabled=False)
                window["Start"].update(disabled=False)
