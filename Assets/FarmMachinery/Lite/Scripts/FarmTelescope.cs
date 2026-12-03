using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>
    /// A multi-stage telescopic ram between two anchor points (tipping body, folding wings). The stages are modelled closed,
    /// pivoting at the base anchor; they are aimed at the top anchor and spread over the current length.
    /// </summary>
    public sealed class FarmTelescope : MonoBehaviour
    {
        [SerializeField] private Transform baseAnchor;
        [SerializeField] private Transform topAnchor;
        [SerializeField] private Transform[] stages = Array.Empty<Transform>();
        [SerializeField] private float stageLength = 0.8f;

        private Vector3 _restDirection;
        private Quaternion[] _restRotations;

        private void Awake()
        {
            if (baseAnchor != null) Prepare();       // remember the closed pose before anything moves the anchors
        }

        private void LateUpdate() => Apply();

        /// <summary>Places the stages for the current anchor positions.</summary>
        public void Apply()
        {
            Prepare();
            var span = transform.InverseTransformPoint(topAnchor.position) - transform.InverseTransformPoint(baseAnchor.position);
            var length = span.magnitude;
            if (length < 1e-4f) return;
            var turn = Quaternion.FromToRotation(_restDirection, span / length);
            var extra = Mathf.Max(0f, length - stageLength);
            for (var i = 0; i < stages.Length; i++)
            {
                var along = stages.Length > 1 ? extra * i / (stages.Length - 1) : 0f;
                stages[i].position = baseAnchor.position + transform.TransformDirection(span / length) * along;
                stages[i].rotation = transform.rotation * turn * _restRotations[i];
            }
        }

        /// <summary>Remembers the closed pose. Editor tools call it before they move the anchors of a freshly added ram.</summary>
        public void Prepare()
        {
            if (_restRotations != null) return;
            _restDirection = (transform.InverseTransformPoint(topAnchor.position) - transform.InverseTransformPoint(baseAnchor.position)).normalized;
            _restRotations = Array.ConvertAll(stages, stage => Quaternion.Inverse(transform.rotation) * stage.rotation);
        }
    }
}
