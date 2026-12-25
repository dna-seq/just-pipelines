# Leave out pairs whose two ends lie on one piece between two neighbouring sites of the enzyme: DNA that was never
# ligated, or a piece ligated to itself. Reads sorted pairs, writes the others.
#   awk -v sites=DIR_OF_RESTRICTION_PY -v left_out=FILE_FOR_THE_NUMBER -f same_fragment.awk
#
# After the ligation the bases of the site are on both sides of the junction, so an end inside a site belongs to
# the piece on its left and on its right. The ends are apart only if a whole site lies between them.
BEGIN { FS = "\t" }
/^#/ || $2 != $4 { print; next }
{
    if ($2 != contig) {
        if (file) close(file)
        contig = $2; file = sites "/" contig; start = -1; more = 1
    }
    while (more && start < $3 + 0) {
        if ((getline line < file) > 0) { split(line, site, "\t"); start = site[1] + 0; end = site[2] + 0 }
        else more = 0
    }
    if (more && end < $5 + 0) print; else same++
}
END { print same + 0 > left_out }
