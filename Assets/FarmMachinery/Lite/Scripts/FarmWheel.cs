using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>A wheel (or roller) that turns about its local X axis by the distance it travels.</summary>
    [Serializable]
    public sealed class FarmWheel
    {
        public Transform wheel;
        public float radius = 0.5f;

        private Quaternion _rest;
        private float _angle;
        private bool _ready;

        public void Roll(float distance)
        {
            if (!_ready)
            {
                _rest = wheel.localRotation;
                _ready = true;
            }
            _angle = Mathf.Repeat(_angle + distance / radius * Mathf.Rad2Deg, 360f);
            wheel.localRotation = _rest * Quaternion.AngleAxis(_angle, Vector3.right);
        }
    }
}
