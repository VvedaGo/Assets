using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>
    /// Keeps telescopic rams pointed at each other: the barrel and the rod are children of the two parts they join, and
    /// every frame both are turned so that their axis follows the line between their pivots.
    /// </summary>
    [DefaultExecutionOrder(100)]
    public sealed class FarmRams : MonoBehaviour
    {
        [Serializable]
        public sealed class Ram
        {
            public Transform cylinder;
            public Transform rod;

            [NonSerialized] public Vector3 RestDirection;
            [NonSerialized] public Quaternion CylinderRest, RodRest;
        }

        [SerializeField] private Ram[] rams = Array.Empty<Ram>();

        private void Awake()
        {
            foreach (var ram in rams)
            {
                ram.RestDirection = transform.InverseTransformDirection(ram.rod.position - ram.cylinder.position);
                ram.CylinderRest = Quaternion.Inverse(transform.rotation) * ram.cylinder.rotation;
                ram.RodRest = Quaternion.Inverse(transform.rotation) * ram.rod.rotation;
            }
        }

        private void LateUpdate()
        {
            foreach (var ram in rams)
            {
                // the barrel pivot and the rod pivot do not move when the two halves turn, so the aim is stable
                var now = transform.InverseTransformDirection(ram.rod.position - ram.cylinder.position);
                var turn = transform.rotation * Quaternion.FromToRotation(ram.RestDirection, now);
                ram.cylinder.rotation = turn * ram.CylinderRest;
                ram.rod.rotation = turn * ram.RodRest;
            }
        }
    }
}
