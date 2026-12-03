using System.Collections.Generic;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>
    /// Coupling of a tractor: one implement on the linkage, or a train of trailers on the drawbar (a trailer with a rear fork
    /// takes the next one).
    /// </summary>
    public sealed class FarmHitch : MonoBehaviour
    {
        [SerializeField] private FarmLinkage linkage;
        [SerializeField] private Transform drawbar;
        [SerializeField] private float reach = 1.6f;

        private FarmImplement _mounted;
        private FarmImplement _towed;

        public FarmImplement Mounted => _mounted;
        public FarmImplement Towed => _towed;

        public IEnumerable<FarmImplement> Attached
        {
            get
            {
                if (_mounted != null) yield return _mounted;
                for (var trailer = _towed; trailer != null; trailer = trailer.Next) yield return trailer;
            }
        }

        private FarmImplement Tail
        {
            get
            {
                var trailer = _towed;
                while (trailer != null && trailer.Next != null) trailer = trailer.Next;
                return trailer;
            }
        }

        /// <summary>The free implement whose front point is closest to a free coupling of this tractor, within reach.</summary>
        public FarmImplement FindCandidate()
        {
            FarmImplement best = null;
            var bestDistance = reach;
            foreach (var implement in FarmImplement.All)
            {
                if (implement.Owner != null) continue;
                var point = CouplingFor(implement.Mount);
                if (point == null) continue;
                var distance = Vector3.ProjectOnPlane(implement.FrontPoint.position - point.position, Vector3.up).magnitude;
                if (distance >= bestDistance) continue;
                best = implement;
                bestDistance = distance;
            }
            return best;
        }

        /// <summary>Picks up the candidate in reach; with none in reach drops the last coupled implement.</summary>
        public void ToggleCoupling()
        {
            var candidate = FindCandidate();
            if (candidate != null) Attach(candidate);
            else DetachLast();
        }

        public void Attach(FarmImplement implement)
        {
            if (implement.Mount == FarmMount.Linkage)
            {
                _mounted = implement;
            }
            else
            {
                var tail = Tail;
                if (tail == null) _towed = implement;
                else tail.Next = implement;
            }
            implement.Attach(this);
        }

        public void DetachLast()
        {
            if (_mounted != null)
            {
                linkage.Lower();
                _mounted.Detach();
                _mounted = null;
                return;
            }
            var tail = Tail;
            if (tail == null) return;
            if (tail == _towed) _towed = null;
            else
                for (var trailer = _towed; trailer != null; trailer = trailer.Next)
                    if (trailer.Next == tail) trailer.Next = null;
            tail.Detach();
        }

        /// <summary>Moves everything coupled; call after the tractor has moved.</summary>
        public void Follow(float deltaTime)
        {
            if (_mounted != null)
                _mounted.FollowLinkage(linkage.LinkPoint, Quaternion.Euler(0f, transform.eulerAngles.y, 0f), deltaTime);
            var fork = drawbar;
            for (var trailer = _towed; trailer != null; trailer = trailer.Next)
            {
                trailer.FollowDrawbar(fork, deltaTime);
                fork = trailer.RearHitch;
            }
        }

        private Transform CouplingFor(FarmMount mount)
        {
            if (_mounted != null) return null;
            if (mount == FarmMount.Linkage) return _towed == null ? linkage.LinkPoint : null;
            var tail = Tail;
            return tail == null ? drawbar : tail.RearHitch;
        }
    }
}
