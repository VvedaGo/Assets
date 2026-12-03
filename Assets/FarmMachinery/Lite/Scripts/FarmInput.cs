using UnityEngine;
#if FMS_INPUT_SYSTEM && ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace FarmMachinery
{
    public enum FarmKey { Forward, Back, Left, Right, Brake, Couple, Lift, Use, Door, NextTractor, Camera, Help }

    /// <summary>Keyboard of the demo: Input System when the project uses it, otherwise the built-in Input Manager.</summary>
    public static class FarmInput
    {
#if FMS_INPUT_SYSTEM && ENABLE_INPUT_SYSTEM
        public static bool Held(FarmKey key)
        {
            var board = Keyboard.current;
            if (board == null) return false;
            switch (key)
            {
                case FarmKey.Forward: return board.wKey.isPressed || board.upArrowKey.isPressed;
                case FarmKey.Back: return board.sKey.isPressed || board.downArrowKey.isPressed;
                case FarmKey.Left: return board.aKey.isPressed || board.leftArrowKey.isPressed;
                case FarmKey.Right: return board.dKey.isPressed || board.rightArrowKey.isPressed;
                case FarmKey.Brake: return board.spaceKey.isPressed;
                default: return false;
            }
        }

        public static bool Pressed(FarmKey key)
        {
            var board = Keyboard.current;
            if (board == null) return false;
            switch (key)
            {
                case FarmKey.Couple: return board.eKey.wasPressedThisFrame;
                case FarmKey.Lift: return board.rKey.wasPressedThisFrame;
                case FarmKey.Use: return board.fKey.wasPressedThisFrame;
                case FarmKey.Door: return board.gKey.wasPressedThisFrame;
                case FarmKey.NextTractor: return board.tabKey.wasPressedThisFrame;
                case FarmKey.Camera: return board.cKey.wasPressedThisFrame;
                case FarmKey.Help: return board.hKey.wasPressedThisFrame;
                default: return false;
            }
        }
#elif ENABLE_LEGACY_INPUT_MANAGER
        public static bool Held(FarmKey key)
        {
            switch (key)
            {
                case FarmKey.Forward: return Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.UpArrow);
                case FarmKey.Back: return Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.DownArrow);
                case FarmKey.Left: return Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.LeftArrow);
                case FarmKey.Right: return Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.RightArrow);
                case FarmKey.Brake: return Input.GetKey(KeyCode.Space);
                default: return false;
            }
        }

        public static bool Pressed(FarmKey key)
        {
            switch (key)
            {
                case FarmKey.Couple: return Input.GetKeyDown(KeyCode.E);
                case FarmKey.Lift: return Input.GetKeyDown(KeyCode.R);
                case FarmKey.Use: return Input.GetKeyDown(KeyCode.F);
                case FarmKey.Door: return Input.GetKeyDown(KeyCode.G);
                case FarmKey.NextTractor: return Input.GetKeyDown(KeyCode.Tab);
                case FarmKey.Camera: return Input.GetKeyDown(KeyCode.C);
                case FarmKey.Help: return Input.GetKeyDown(KeyCode.H);
                default: return false;
            }
        }
#else
        public static bool Held(FarmKey key) => false;
        public static bool Pressed(FarmKey key) => false;
#endif
    }
}
