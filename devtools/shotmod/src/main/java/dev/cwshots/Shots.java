package dev.cwshots;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;

/** Dev-only: runs run/shots.txt once a world is joined (cmd ..., wait n, shot name, quit). Never shipped. */
@Mod(value = "cwshots", dist = Dist.CLIENT)
public class Shots {

    private final List<String> script = new ArrayList<>();
    private int line, wait = 100;
    private boolean done, asked;

    public Shots() {
        try {
            Path file = Path.of("shots.txt");
            if (Files.exists(file))
                script.addAll(Files.readAllLines(file));
        } catch (Exception e) {
            e.printStackTrace();
        }
        NeoForge.EVENT_BUS.addListener(ClientTickEvent.Post.class, event -> tick());
    }

    private boolean keepScreen;
    private int menuStep, menuWait;

    /**
     * A script whose first line is "customize <world type path> <shots> <scroll>": from the title screen, opens
     * Create New World, picks the world type whose id ends in that path, opens its Customize screen and takes that
     * many screenshots, scrolling by so much between them. No world is made.
     */
    private void menu(Minecraft mc) {
        String[] args = script.get(0).trim().split(" ");
        String type = args.length > 1 ? args[1] : "city";
        int shots = args.length > 2 ? Integer.parseInt(args[2]) : 6;
        double scroll = args.length > 3 ? Double.parseDouble(args[3]) : 6;
        if (menuWait-- > 0)
            return;
        var create = net.minecraft.client.gui.screens.worldselection.CreateWorldScreen.class;
        if (menuStep == 0 && mc.screen instanceof net.minecraft.client.gui.screens.TitleScreen title) {
            net.minecraft.client.gui.screens.worldselection.CreateWorldScreen.openFresh(mc, () -> mc.setScreen(title));
            menuStep = 1;
            menuWait = 40;
        } else if (menuStep == 1 && create.isInstance(mc.screen)) {
            var screen = (net.minecraft.client.gui.screens.worldselection.CreateWorldScreen) mc.screen;
            var state = screen.getUiState();
            var all = new java.util.ArrayList<>(state.getNormalPresetList());
            all.addAll(state.getAltPresetList());
            for (var entry : all)
                if (entry.preset() != null && entry.preset().unwrapKey().map(k -> k.identifier().getPath().equals(type)).orElse(false)) {
                    state.setWorldType(entry);
                    var editor = state.getPresetEditor();
                    System.out.println("CWSHOTS: world type " + entry.preset().unwrapKey().get().identifier() + " editor " + editor);
                    if (editor != null)
                        mc.setScreen(editor.createEditScreen(screen, state.getSettings()));
                }
            menuStep = 2;
            menuWait = 30;
        } else if (menuStep >= 2 && menuStep < 2 + shots) {
            int n = menuStep - 2;
            System.out.println("CWSHOTS: customize shot " + n + " of " + (mc.screen == null ? null : mc.screen.getClass().getSimpleName()));
            Screenshot.grab(mc.gameDirectory, "customize_" + n + ".png", mc.getMainRenderTarget(), 1, m -> {});
            if (mc.screen != null)
                mc.screen.mouseScrolled(mc.getWindow().getGuiScaledWidth() / 2.0, mc.getWindow().getGuiScaledHeight() / 2.0, 0, -scroll);
            menuStep++;
            menuWait = 12;
        } else if (menuStep >= 2 + shots) {
            done = true;
            System.out.println("CWSHOTS: complete");
        }
    }

    private void tick() {
        Minecraft mc = Minecraft.getInstance();
        // "experimental settings: back up?" on the way into a world: go on without one
        if (mc.level == null && mc.screen instanceof net.minecraft.client.gui.screens.BackupConfirmScreen confirm && !asked) {
            asked = true;
            try {
                var f = net.minecraft.client.gui.screens.BackupConfirmScreen.class.getDeclaredField("onProceed");
                f.setAccessible(true);
                ((net.minecraft.client.gui.screens.BackupConfirmScreen.Listener) f.get(confirm)).proceed(false, false);
            } catch (Exception e) {
                e.printStackTrace();
            }
            return;
        }
        if (!done && !script.isEmpty() && script.get(0).trim().startsWith("customize") && mc.level == null) {
            menu(mc);
            return;
        }
        if (done || script.isEmpty() || mc.player == null || mc.level == null || mc.getSingleplayerServer() == null)
            return;
        if (mc.screen != null && !keepScreen)
            mc.setScreen(null);
        if (!keepScreen)
            mc.options.hideGui = true;
        if (wait-- > 0)
            return;
        while (line < script.size()) {
            String s = script.get(line++).trim();
            if (s.isEmpty() || s.startsWith("#"))
                continue;
            System.out.println("CWSHOTS: " + s);
            if (s.startsWith("screen ")) { // screen keep|close: leave an opened screen (a container) up for a shot
                keepScreen = s.endsWith("keep");
                mc.options.hideGui = !keepScreen;
            } else if (s.startsWith("cmd ")) {
                var server = mc.getSingleplayerServer();
                String command = s.substring(4);
                server.execute(() -> server.getCommands().performPrefixedCommand(
                        server.createCommandSourceStack().withSuppressedOutput(), command));
            } else if (s.startsWith("wait ")) {
                wait = Integer.parseInt(s.substring(5).trim());
                return;
            } else if (s.startsWith("shot ")) {
                Screenshot.grab(mc.gameDirectory, s.substring(5).trim() + ".png", mc.getMainRenderTarget(), 1, m -> {});
                wait = 5;
                return;
            } else if (s.equals("attack")) {
                // a left click on the block looked at (a punch: what starts breaking it)
                if (mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit
                        && hit.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK)
                    mc.gameMode.startDestroyBlock(hit.getBlockPos(), hit.getDirection());
                else
                    System.out.println("CWSHOTS: nothing to punch: " + mc.hitResult);
            } else if (s.startsWith("creative ")) {
                // creative <tab id> <row>: the creative inventory open on that tab, scrolled to that row (the
                // player must be in creative mode; follow with `screen keep` before it and a wait after)
                String[] p = s.substring(9).trim().split(" ");
                try {
                    var tab = net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB
                            .getValue(net.minecraft.resources.Identifier.parse(p[0]));
                    var type = net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen.class;
                    var selected = type.getDeclaredField("selectedTab");
                    selected.setAccessible(true);
                    selected.set(null, tab);
                    var screen = new net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen(mc.player,
                            mc.player.connection.enabledFeatures(), mc.options.operatorItemsTab().get());
                    mc.setScreen(screen);
                    int rows = Math.max(1, (screen.getMenu().items.size() + 8) / 9 - 5);
                    float scroll = Math.min(1F, Integer.parseInt(p[1]) / (float) rows);
                    var offs = type.getDeclaredField("scrollOffs");
                    offs.setAccessible(true);
                    offs.setFloat(screen, scroll);
                    screen.getMenu().scrollTo(scroll);
                    System.out.println("CWSHOTS: creative tab " + p[0] + " has " + screen.getMenu().items.size() + " items");
                } catch (Exception e) {
                    e.printStackTrace();
                }
                wait = 5;
                return;
            } else if (s.equals("use")) {
                // a right click on the block looked at (survival or creative: a spectator uses nothing)
                if (mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit
                        && hit.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK)
                    mc.gameMode.useItemOn(mc.player, net.minecraft.world.InteractionHand.MAIN_HAND, hit);
                else if (mc.hitResult instanceof net.minecraft.world.phys.EntityHitResult hit)
                    mc.gameMode.interact(mc.player, hit.getEntity(), net.minecraft.world.InteractionHand.MAIN_HAND);
                else
                    System.out.println("CWSHOTS: nothing to use: " + mc.hitResult);
                wait = 2;
                return;
            } else if (s.startsWith("hold ")) {
                // hold forward|back|left|right|jump|sneak on|off: a key held down until let go
                String[] p = s.substring(5).trim().split(" ");
                var o = mc.options;
                var key = switch (p[0]) {
                    case "forward" -> o.keyUp;
                    case "back" -> o.keyDown;
                    case "left" -> o.keyLeft;
                    case "right" -> o.keyRight;
                    case "jump" -> o.keyJump;
                    default -> o.keyShift;
                };
                key.setDown(p.length < 2 || p[1].equals("on"));
            } else if (s.startsWith("camera ")) { // camera first|back|front
                mc.options.setCameraType(s.endsWith("back") ? net.minecraft.client.CameraType.THIRD_PERSON_BACK
                        : s.endsWith("front") ? net.minecraft.client.CameraType.THIRD_PERSON_FRONT
                                : net.minecraft.client.CameraType.FIRST_PERSON);
            } else if (s.equals("where")) { // the player's place and what they ride, to the log
                System.out.println("CWSHOTS: at " + mc.player.position() + " riding " + mc.player.getVehicle());
            } else if (s.startsWith("press ")) { // press <part of a button's label>: on the screen that is up
                String want = s.substring(6).trim().toLowerCase(java.util.Locale.ROOT);
                boolean pressed = false;
                if (mc.screen != null)
                    for (var child : mc.screen.children())
                        if (child instanceof net.minecraft.client.gui.components.AbstractButton button && button.active
                                && button.getMessage().getString().toLowerCase(java.util.Locale.ROOT).contains(want)) {
                            System.out.println("CWSHOTS: pressing \"" + button.getMessage().getString() + "\"");
                            button.onPress(new net.minecraft.client.input.InputWithModifiers() {
                                @Override
                                public int input() {
                                    return 0;
                                }

                                @Override
                                public int modifiers() {
                                    return 0;
                                }
                            });
                            pressed = true;
                            break;
                        }
                if (!pressed)
                    System.out.println("CWSHOTS: no button \"" + want + "\" on " + mc.screen);
            } else if (s.startsWith("near ")) { // near <part of a type id> <blocks>: every such entity round the player, to the log
                String[] p = s.split(" ");
                double reach = Double.parseDouble(p[2]);
                List<net.minecraft.world.entity.Entity> found = new ArrayList<>();
                for (net.minecraft.world.entity.Entity e : mc.level.entitiesForRendering())
                    if (e.distanceTo(mc.player) <= reach && net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE
                            .getKey(e.getType()).toString().contains(p[1]))
                        found.add(e);
                found.sort(java.util.Comparator.comparingDouble(e -> e.distanceTo(mc.player)));
                for (net.minecraft.world.entity.Entity e : found)
                    System.out.println("CWSHOTS: near " + net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE
                            .getKey(e.getType()).getPath() + " " + e.position() + " yaw " + e.getYRot());
                System.out.println("CWSHOTS: near " + p[1] + ": " + found.size() + " within " + reach);
            } else if (s.equals("quit")) {
                done = true;
                System.out.println("CWSHOTS: complete");
                return;
            }
        }
        if (!done) {
            done = true;
            System.out.println("CWSHOTS: complete");
        }
    }
}
