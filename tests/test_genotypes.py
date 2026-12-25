from genotypes import haploid_genotypes, mito_genotypes, one_copy


def _record(contig: str, position: int, keys: str, values: str) -> str:
    return f"{contig}\t{position}\t.\tA\tG\t50\tPASS\t.\t{keys}\t{values}\n"


def test_majority_mitochondrial_variants_have_one_allele() -> None:
    lines = [
        _record("MT", p, "GT:AD:AF", f"0/1:1,1:{af}") for p, af in ((1, "0.98"), (2, "0.5"), (3, "0.07"))
    ]
    genotypes = [line.split("\t")[9].split(":")[0] for line in mito_genotypes(lines)]
    assert genotypes == ["1", "1", "0/1"]


def test_one_copy_keeps_the_likelihoods_of_single_alleles() -> None:
    assert one_copy("1/1", "50,30,0") == ("1", "50,0")
    assert one_copy("2/2", "90,80,70,60,50,0") == ("2", "90,70,0")
    assert one_copy("0/1", "50,0,50") == ("0/1", "50,0,50")


def test_only_x_and_y_outside_the_par_become_haploid() -> None:
    par = [("chrX", 10000, 2781479)]
    lines = [
        _record("chr1", 5, "GT:PL", "1/1:50,30,0"),
        _record("chrX", 10001, "GT:PL", "1/1:50,30,0"),
        _record("chrX", 2781480, "GT:PL", "1/1:50,30,0"),
    ]
    values = [line.rstrip().split("\t")[9] for line in haploid_genotypes(lines, {"chrX", "chrY"}, par)]
    assert values == ["1/1:50,30,0", "1/1:50,30,0", "1:50,0"]
