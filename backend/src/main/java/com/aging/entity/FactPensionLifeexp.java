package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;

/**
 * 全国养老服务与保障年度指标
 */
@Data
@TableName("fact_pension_lifeexp")
public class FactPensionLifeexp {

    /** 主键 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 年份 */
    private Integer year;

    /** 养老床位（万张） */
    @TableField("care_beds_10k")
    private BigDecimal careBeds10k;

    /** 注册登记养老机构（万个） */
    @TableField("care_institutions_10k")
    private BigDecimal careInstitutions10k;

    /** 人均预期寿命（岁） */
    private BigDecimal lifeExpectancy;

    /** 基本养老保险参保人数（万人） */
    @TableField("pension_insured_10k")
    private BigDecimal pensionInsured10k;

    /** 老年人口抚养比（%） */
    private BigDecimal elderlyDepRatio;

    /** 来源标识 */
    private String dataSource;
}