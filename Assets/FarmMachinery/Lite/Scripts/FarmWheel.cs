using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>A wheel, roller or disc gang that turns about its own axis by the distance it travels.</summary>
    [Serializable]
    public sealed class FarmWheel
    {
        public Transform wheel;
        public float radius = 0.5f;
        public Vector3 axis = Vector3.right;

        [NonSerialized] private Quaternion _rest;
        [NonSerialized] private float _angle;
        [NonSerialized] private bool _ready;

        public void Roll(float distance) => Turn(distance / radius * Mathf.Rad2Deg);

        public void Turn(float degrees)
        {
            if (!_ready)
            {
                _rest = wheel.localRotation;
                _ready = true;
            }
            _angle = Mathf.Repeat(_angle + degrees, 360f);
            wheel.localRotation = _rest * Quaternion.AngleAxis(_angle, axis);
        }
    }
}
